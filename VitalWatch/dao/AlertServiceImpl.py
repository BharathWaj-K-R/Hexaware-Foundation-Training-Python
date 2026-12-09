from datetime import datetime

from dao.IAlertService import IAlertService
from entity.Alert import Alert
from exception.AlertNotFoundException import AlertNotFoundException
from exception.PatientNotFoundException import PatientNotFoundException
from util.DBConnUtil import DBConnUtil
from util.MongoDBConnUtil import MongoDBConnUtil
from util.PropertyUtil import PropertyUtil


class AlertServiceImpl(IAlertService):
    def __init__(self):
        self.connection = DBConnUtil.get_connection()
        self.mongo_client = MongoDBConnUtil.GetClient()
        self.mongo_database = MongoDBConnUtil.GetDatabase(self.mongo_client)
        MongoDBConnUtil.EnsureCollections(self.mongo_database)
        self.mongo_alerts = self.mongo_database["alerts"]
        self.LastAlertCreated = False

    def _create_alert(self, row):
        if row is None:
            return None
        return Alert(row[0], row[1], row[2], row[3], row[4], row[5], row[6])

    def CreateAlertIfRequired(self, PatientID, EWSResult):
        self.LastAlertCreated = False
        score = int(EWSResult.get("score", 0))
        threshold = int(PropertyUtil.GetEWSConfig()["alert_threshold_score"])
        if score < threshold:
            return None

        cursor = self.connection.cursor()
        cursor.execute("SELECT PatientID FROM Patient WHERE PatientID = %s", (PatientID,))
        if cursor.fetchone() is None:
            cursor.close()
            raise PatientNotFoundException(f"Patient with ID {PatientID} was not found.")
        cursor.execute(
            """SELECT AlertID, PatientID, Severity, TriggeredAt, Status,
                      AcknowledgedBy, AcknowledgedAt
               FROM Alert WHERE PatientID = %s AND Status IN ('Open', 'Acknowledged')
               ORDER BY TriggeredAt DESC LIMIT 1""",
            (PatientID,),
        )
        existing = cursor.fetchone()
        if existing:
            cursor.close()
            return self._create_alert(existing)

        triggered_at = datetime.now().replace(microsecond=0)
        severity = EWSResult.get("severity", "Medium")
        cursor.execute(
            """INSERT INTO Alert (PatientID, Severity, TriggeredAt, Status,
                                  AcknowledgedBy, AcknowledgedAt)
               VALUES (%s, %s, %s, 'Open', NULL, NULL)""",
            (PatientID, severity, triggered_at),
        )
        alert_id = cursor.lastrowid
        self.connection.commit()
        cursor.close()
        alert = Alert(alert_id, PatientID, severity, triggered_at)
        self.LastAlertCreated = True
        self._save_mongo_alert(alert, score)
        return alert

    def _save_mongo_alert(self, Alert, Score=None):
        try:
            self.mongo_alerts.update_one(
                {"AlertID": int(Alert.AlertID)},
                {"$set": {
                    "AlertID": int(Alert.AlertID),
                    "PatientID": int(Alert.PatientID),
                    "Severity": Alert.Severity,
                    "TriggeredAt": Alert.TriggeredAt,
                    "Status": Alert.Status,
                    "AcknowledgedBy": Alert.AcknowledgedBy,
                    "AcknowledgedAt": Alert.AcknowledgedAt,
                    "Score": Score,
                }},
                upsert=True,
            )
        except Exception as exc:
            print("Warning: alert saved in MySQL, but MongoDB alert copy failed:", exc)

    def GetAlertById(self, AlertID):
        cursor = self.connection.cursor()
        cursor.execute(
            """SELECT AlertID, PatientID, Severity, TriggeredAt, Status,
                      AcknowledgedBy, AcknowledgedAt
               FROM Alert WHERE AlertID = %s""",
            (AlertID,),
        )
        row = cursor.fetchone()
        cursor.close()
        if row is None:
            raise AlertNotFoundException(f"Alert with ID {AlertID} was not found.")
        return self._create_alert(row)

    def GetAllAlerts(self):
        cursor = self.connection.cursor()
        cursor.execute(
            """SELECT a.AlertID, a.PatientID, a.Severity, a.TriggeredAt,
                      a.Status, a.AcknowledgedBy, a.AcknowledgedAt,
                      p.FirstName, p.LastName
               FROM Alert a JOIN Patient p ON p.PatientID = a.PatientID
               ORDER BY a.TriggeredAt DESC"""
        )
        rows = cursor.fetchall()
        cursor.close()
        return rows

    def AcknowledgeAlert(self, AlertID, NurseID):
        if int(NurseID) <= 0:
            raise ValueError("Nurse ID must be a positive number.")
        alert = self.GetAlertById(AlertID)
        if alert.Status == "Resolved":
            raise ValueError("A resolved alert cannot be acknowledged.")
        acknowledged_at = datetime.now().replace(microsecond=0)
        cursor = self.connection.cursor()
        cursor.execute(
            """UPDATE Alert SET Status = 'Acknowledged', AcknowledgedBy = %s,
                      AcknowledgedAt = %s WHERE AlertID = %s""",
            (str(NurseID), acknowledged_at, AlertID),
        )
        self.connection.commit()
        cursor.close()
        alert.Status = "Acknowledged"
        alert.AcknowledgedBy = str(NurseID)
        alert.AcknowledgedAt = acknowledged_at
        self._save_mongo_alert(alert)
        return alert

    def ResolveAlert(self, AlertID):
        alert = self.GetAlertById(AlertID)
        cursor = self.connection.cursor()
        cursor.execute("UPDATE Alert SET Status = 'Resolved' WHERE AlertID = %s", (AlertID,))
        self.connection.commit()
        cursor.close()
        alert.Status = "Resolved"
        self._save_mongo_alert(alert)
        return alert

    def SyncExistingAlertsToMongo(self):
        cursor = self.connection.cursor()
        cursor.execute(
            """SELECT AlertID, PatientID, Severity, TriggeredAt, Status,
                      AcknowledgedBy, AcknowledgedAt FROM Alert"""
        )
        rows = cursor.fetchall()
        cursor.close()
        for row in rows:
            alert = self._create_alert(row)
            self._save_mongo_alert(alert)
        return len(rows)

    def ResolveOpenAlertsForPatients(self, PatientIDs):
        if not PatientIDs:
            return 0
        placeholders = ",".join(["%s"] * len(PatientIDs))
        cursor = self.connection.cursor()
        cursor.execute(
            f"UPDATE Alert SET Status = 'Resolved' WHERE PatientID IN ({placeholders}) AND Status IN ('Open', 'Acknowledged')",
            tuple(PatientIDs),
        )
        affected = cursor.rowcount
        self.connection.commit()
        cursor.close()
        self.mongo_alerts.update_many(
            {
                "PatientID": {"$in": [int(patient_id) for patient_id in PatientIDs]},
                "Status": {"$in": ["Open", "Acknowledged"]},
            },
            {"$set": {"Status": "Resolved"}},
        )
        return affected

    def Close(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
        if self.mongo_client:
            self.mongo_client.close()
