from datetime import datetime

from dao.IMonitoringService import IMonitoringService
from entity.VitalReading import VitalReading
from exception.DeviceNotFoundException import DeviceNotFoundException
from exception.DeviceOfflineException import DeviceOfflineException
from exception.PatientNotFoundException import PatientNotFoundException
from util.DBConnUtil import DBConnUtil
from util.MongoDBConnUtil import MongoDBConnUtil
from util.PropertyUtil import PropertyUtil


def CalculateEWSFromReadings(Readings, Config=None):
    """Small configurable demonstration score. It is not a validated clinical score."""
    config = Config or PropertyUtil.GetEWSConfig()
    latest = {}
    for reading in Readings:
        if reading.VitalType not in latest or reading.RecordedAt > latest[reading.VitalType].RecordedAt:
            latest[reading.VitalType] = reading

    points = 0
    details = {}
    for vital_type, reading in latest.items():
        value = reading.ReadingValue
        score = 0
        if vital_type == "HeartRate":
            if value < config["heart_rate_critical_low"] or value >= config["heart_rate_critical_high"]:
                score = 2
            elif value < config["heart_rate_low"] or value > config["heart_rate_high"]:
                score = 1
        elif vital_type == "SpO2":
            if value < config["spo2_critical_low"]:
                score = 2
            elif value < config["spo2_low"]:
                score = 1
        elif vital_type == "Temperature":
            if value < config["temperature_critical_low"] or value >= config["temperature_critical_high"]:
                score = 2
            elif value < config["temperature_low"] or value > config["temperature_high"]:
                score = 1
        details[vital_type] = {"value": value, "points": score}
        points += score

    if points >= 5:
        severity = "Critical"
    elif points >= 3:
        severity = "High"
    elif points >= 2:
        severity = "Medium"
    else:
        severity = "Low"

    return {
        "score": points,
        "severity": severity,
        "details": details,
        "missing_vitals": sorted(set(VitalReading.VALID_TYPES) - set(latest)),
        "calculated_at": datetime.now().replace(microsecond=0),
        "notice": "Educational simulation only. This score is not clinically validated.",
    }


class MonitoringServiceImpl(IMonitoringService):
    def __init__(self):
        self.connection = DBConnUtil.get_connection()
        self.mongo_client = MongoDBConnUtil.GetClient()
        self.mongo_database = MongoDBConnUtil.GetDatabase(self.mongo_client)
        MongoDBConnUtil.EnsureCollections(self.mongo_database)
        self.mongo_readings = self.mongo_database["vital_readings"]

    def RecordVitalReading(self, VitalReading):
        VitalReading.Validate()
        cursor = self.connection.cursor()
        cursor.execute(
            """SELECT d.PatientID, d.Status, p.Status
               FROM Device d JOIN Patient p ON p.PatientID = d.PatientID
               WHERE d.DeviceID = %s""",
            (VitalReading.DeviceID,),
        )
        device = cursor.fetchone()
        if device is None:
            cursor.close()
            raise DeviceNotFoundException(f"Device with ID {VitalReading.DeviceID} was not found.")
        if device[1] != "Active":
            cursor.close()
            raise DeviceOfflineException(f"Device {VitalReading.DeviceID} is {device[1]}.")
        if device[2] != "Active":
            cursor.close()
            raise ValueError("Readings cannot be recorded for a non-active patient.")

        VitalReading.PatientID = device[0]
        cursor.execute(
            """INSERT INTO VitalReading (DeviceID, VitalType, ReadingValue, RecordedAt)
               VALUES (%s, %s, %s, %s)""",
            (VitalReading.DeviceID, VitalReading.VitalType, VitalReading.ReadingValue,
             VitalReading.RecordedAt),
        )
        VitalReading.ReadingID = cursor.lastrowid
        self.connection.commit()
        cursor.close()

        mongo_saved = True
        try:
            # A deterministic event key makes retries and startup synchronization
            # idempotent: one MySQL ReadingID maps to one MongoDB event document.
            event_id = f"mysql-reading-{int(VitalReading.ReadingID)}"
            self.mongo_readings.update_one(
                {"EventID": event_id},
                {"$set": {
                    "EventID": event_id,
                    "ReadingID": int(VitalReading.ReadingID),
                    "PatientID": int(VitalReading.PatientID),
                    "DeviceID": int(VitalReading.DeviceID),
                    "VitalType": VitalReading.VitalType,
                    "ReadingValue": float(VitalReading.ReadingValue),
                    "RecordedAt": VitalReading.RecordedAt,
                    "Source": VitalReading.Source,
                }},
                upsert=True,
            )
        except Exception as exc:
            # SQL remains the authoritative record if an event-mirror write fails.
            mongo_saved = False
            print("Warning: reading saved in MySQL, but MongoDB event copy failed:", exc)

        return {"reading": VitalReading, "mongo_saved": mongo_saved}

    def GetReadingsForPatient(self, PatientID, Limit=50):
        cursor = self.connection.cursor()
        cursor.execute(
            """SELECT r.ReadingID, r.DeviceID, r.VitalType, r.ReadingValue,
                      r.RecordedAt, d.PatientID
               FROM VitalReading r JOIN Device d ON d.DeviceID = r.DeviceID
               WHERE d.PatientID = %s
               ORDER BY r.RecordedAt DESC, r.ReadingID DESC LIMIT %s""",
            (PatientID, int(Limit)),
        )
        rows = cursor.fetchall()
        cursor.close()
        return [VitalReading(row[0], row[1], row[2], row[3], row[4], row[5]) for row in rows]

    def CalculateEarlyWarningScore(self, PatientID):
        cursor = self.connection.cursor()
        cursor.execute("SELECT PatientID FROM Patient WHERE PatientID = %s", (PatientID,))
        patient = cursor.fetchone()
        cursor.close()
        if patient is None:
            raise PatientNotFoundException(f"Patient with ID {PatientID} was not found.")
        readings = self.GetReadingsForPatient(PatientID, 100)
        result = CalculateEWSFromReadings(readings)
        result["patient_id"] = PatientID
        if not readings:
            result["message"] = "No vital readings are available for this patient."
        return result

    def SyncExistingReadingsToMongo(self):
        cursor = self.connection.cursor()
        cursor.execute(
            """SELECT r.ReadingID, r.DeviceID, d.PatientID, r.VitalType,
                      r.ReadingValue, r.RecordedAt
               FROM VitalReading r JOIN Device d ON d.DeviceID = r.DeviceID"""
        )
        rows = cursor.fetchall()
        cursor.close()
        for row in rows:
            self.mongo_readings.update_one(
                {"EventID": f"mysql-reading-{row[0]}"},
                {"$set": {
                    "EventID": f"mysql-reading-{row[0]}",
                    "ReadingID": int(row[0]),
                    "DeviceID": int(row[1]),
                    "PatientID": int(row[2]),
                    "VitalType": row[3],
                    "ReadingValue": float(row[4]),
                    "RecordedAt": row[5],
                    "Source": "MYSQL_SEED_SYNC",
                }},
                upsert=True,
            )
        return len(rows)

    def GetMongoReadingCount(self, PatientID):
        return self.mongo_readings.count_documents({"PatientID": int(PatientID)})

    def GetDisconnectedDevices(self, TimeoutSeconds=300):
        cursor = self.connection.cursor()
        cursor.execute(
            """SELECT d.DeviceID, d.PatientID, d.DeviceType, d.Status,
                      MAX(v.RecordedAt) AS LastReadingAt
               FROM Device d
               LEFT JOIN VitalReading v ON v.DeviceID = d.DeviceID
               GROUP BY d.DeviceID, d.PatientID, d.DeviceType, d.Status
               ORDER BY d.DeviceID"""
        )
        rows = cursor.fetchall()
        cursor.close()
        now = datetime.now()
        results = []
        for row in rows:
            last_reading = row[4]
            if row[3] != "Active":
                connection_status = row[3].upper()
            elif last_reading is None:
                connection_status = "NO DATA YET"
            elif (now - last_reading).total_seconds() > TimeoutSeconds:
                connection_status = "DISCONNECTED"
            else:
                connection_status = "CONNECTED"
            results.append({
                "device_id": row[0], "patient_id": row[1], "device_type": row[2],
                "device_status": row[3], "last_reading": last_reading,
                "connection_status": connection_status,
            })
        return results

    def Close(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
        if self.mongo_client:
            self.mongo_client.close()
