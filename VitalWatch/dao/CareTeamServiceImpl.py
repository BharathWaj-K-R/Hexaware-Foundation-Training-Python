from datetime import datetime

from dao.ICareTeamService import ICareTeamService
from entity.CareTeamAssignment import CareTeamAssignment
from util.DBConnUtil import DBConnUtil


class CareTeamServiceImpl(ICareTeamService):
    def __init__(self):
        self.connection = DBConnUtil.get_connection()

    def AssignNurse(self, PatientID, NurseID):
        if int(NurseID) <= 0:
            raise ValueError("Nurse ID must be a positive number.")
        cursor = self.connection.cursor()
        cursor.execute("SELECT Status FROM Patient WHERE PatientID = %s", (PatientID,))
        patient = cursor.fetchone()
        if patient is None:
            cursor.close()
            raise ValueError(f"Patient ID {PatientID} does not exist.")
        if patient[0] != "Active":
            cursor.close()
            raise ValueError("A nurse can only be assigned to an active patient.")
        cursor.execute(
            "INSERT INTO CareTeamAssignment (PatientID, NurseID, AssignedFrom) VALUES (%s, %s, %s)",
            (PatientID, int(NurseID), datetime.now().replace(microsecond=0)),
        )
        assignment_id = cursor.lastrowid
        self.connection.commit()
        cursor.close()
        return assignment_id

    def GetAssignments(self, PatientID):
        cursor = self.connection.cursor()
        cursor.execute(
            """SELECT AssignmentID, PatientID, NurseID, AssignedFrom
               FROM CareTeamAssignment WHERE PatientID = %s ORDER BY AssignedFrom DESC""",
            (PatientID,),
        )
        rows = cursor.fetchall()
        cursor.close()
        return [CareTeamAssignment(*row) for row in rows]

    def Close(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
