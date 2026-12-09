from dao.IDeviceService import IDeviceService
from entity.Device import Device
from exception.DeviceNotFoundException import DeviceNotFoundException
from util.DBConnUtil import DBConnUtil


class DeviceServiceImpl(IDeviceService):
    def __init__(self):
        self.connection = DBConnUtil.get_connection()

    def _create_device(self, result):
        if result is None:
            return None
        return Device(result[0], result[1], result[2], result[3])

    def AssignDevice(self, Device):
        Device.Validate()
        cursor = self.connection.cursor()
        cursor.execute("SELECT PatientID, Status FROM Patient WHERE PatientID = %s", (Device.PatientID,))
        patient = cursor.fetchone()
        if patient is None:
            cursor.close()
            raise ValueError(f"Patient ID {Device.PatientID} does not exist.")
        if patient[1] != "Active":
            cursor.close()
            raise ValueError("A device can only be assigned to an active patient.")
        cursor.execute(
            "INSERT INTO Device (PatientID, DeviceType, Status) VALUES (%s, %s, %s)",
            (Device.PatientID, Device.DeviceType, Device.Status),
        )
        Device.DeviceID = cursor.lastrowid
        self.connection.commit()
        cursor.close()
        print("Monitoring device assigned successfully. Device ID:", Device.DeviceID)
        return Device.DeviceID

    def GetDeviceById(self, DeviceID):
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT DeviceID, PatientID, DeviceType, Status FROM Device WHERE DeviceID = %s",
            (DeviceID,),
        )
        result = cursor.fetchone()
        cursor.close()
        if result is None:
            raise DeviceNotFoundException(f"Device with ID {DeviceID} was not found.")
        return self._create_device(result)

    def GetAllDevices(self):
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT DeviceID, PatientID, DeviceType, Status FROM Device ORDER BY DeviceID"
        )
        rows = cursor.fetchall()
        cursor.close()
        return [self._create_device(row) for row in rows]

    def UpdateDeviceStatus(self, DeviceID, Status):
        if Status not in Device.VALID_STATUSES:
            raise ValueError("Invalid device status.")
        cursor = self.connection.cursor()
        cursor.execute("UPDATE Device SET Status = %s WHERE DeviceID = %s", (Status, DeviceID))
        if cursor.rowcount == 0:
            cursor.close()
            raise DeviceNotFoundException(f"Device with ID {DeviceID} was not found.")
        self.connection.commit()
        cursor.close()

    def EnsureDevicesForPatients(self, PatientIDs):
        cursor = self.connection.cursor()
        pairs = []
        for patient_id in PatientIDs:
            cursor.execute(
                "SELECT DeviceID FROM Device WHERE PatientID = %s AND Status = 'Active' ORDER BY DeviceID LIMIT 1",
                (patient_id,),
            )
            row = cursor.fetchone()
            if row:
                device_id = row[0]
            else:
                cursor.execute(
                    "INSERT INTO Device (PatientID, DeviceType, Status) VALUES (%s, 'HeartRateMonitor', 'Active')",
                    (patient_id,),
                )
                device_id = cursor.lastrowid
            pairs.append((patient_id, device_id))
        self.connection.commit()
        cursor.close()
        return pairs

    def Close(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
