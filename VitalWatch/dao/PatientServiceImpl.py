from dao.IPatientService import IPatientService
from entity.Patient import Patient
from entity.Ward import Ward
from exception.PatientNotFoundException import PatientNotFoundException
from util.DBConnUtil import DBConnUtil


class PatientServiceImpl(IPatientService):
    def __init__(self):
        self.connection = DBConnUtil.get_connection()

    def _create_patient(self, result):
        if result is None:
            return None
        return Patient(result[0], result[1], result[2], result[3], result[4])

    def GetAllWards(self):
        cursor = self.connection.cursor()
        cursor.execute("SELECT WardID, WardName FROM Ward ORDER BY WardID")
        rows = cursor.fetchall()
        cursor.close()
        return [Ward(row[0], row[1]) for row in rows]

    def RegisterPatient(self, Patient):
        if not Patient.FirstName.strip() or not Patient.LastName.strip():
            raise ValueError("First name and last name are required.")
        cursor = self.connection.cursor()
        cursor.execute("SELECT WardID FROM Ward WHERE WardID = %s", (Patient.WardID,))
        if cursor.fetchone() is None:
            cursor.close()
            raise ValueError(f"Ward ID {Patient.WardID} does not exist.")
        cursor.execute(
            "INSERT INTO Patient (FirstName, LastName, WardID, Status) VALUES (%s, %s, %s, %s)",
            (Patient.FirstName.strip(), Patient.LastName.strip(), Patient.WardID, Patient.Status),
        )
        Patient.PatientID = cursor.lastrowid
        self.connection.commit()
        cursor.close()
        print("Patient registered successfully. Patient ID:", Patient.PatientID)
        return Patient.PatientID

    def GetPatientById(self, PatientID):
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT PatientID, FirstName, LastName, WardID, Status FROM Patient WHERE PatientID = %s",
            (PatientID,),
        )
        result = cursor.fetchone()
        cursor.close()
        patient = self._create_patient(result)
        if patient is None:
            raise PatientNotFoundException(f"Patient with ID {PatientID} was not found.")
        return patient

    def GetAllPatients(self):
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT PatientID, FirstName, LastName, WardID, Status FROM Patient ORDER BY PatientID"
        )
        rows = cursor.fetchall()
        cursor.close()
        return [self._create_patient(row) for row in rows]

    def EnsureLoadTestPatients(self, Count=300):
        """Create or reuse Count clearly named demo patients. Existing records are not deleted."""
        cursor = self.connection.cursor()
        patient_ids = []
        for number in range(1, Count + 1):
            first_name = f"LoadTest{number:03d}"
            ward_id = ((number - 1) % 10) + 1
            cursor.execute(
                "SELECT PatientID, Status FROM Patient WHERE FirstName = %s AND LastName = %s LIMIT 1",
                (first_name, "Demo"),
            )
            row = cursor.fetchone()
            if row:
                patient_id = row[0]
                if row[1] != "Active":
                    cursor.execute(
                        "UPDATE Patient SET Status = 'Active', WardID = %s WHERE PatientID = %s",
                        (ward_id, patient_id),
                    )
            else:
                cursor.execute(
                    "INSERT INTO Patient (FirstName, LastName, WardID, Status) VALUES (%s, %s, %s, 'Active')",
                    (first_name, "Demo", ward_id),
                )
                patient_id = cursor.lastrowid
            patient_ids.append(patient_id)
        self.connection.commit()
        cursor.close()
        return patient_ids

    def Close(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
