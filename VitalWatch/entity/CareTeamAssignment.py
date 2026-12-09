class CareTeamAssignment:
    def __init__(self, AssignmentID, PatientID, NurseID, AssignedFrom):
        self.AssignmentID = AssignmentID
        self.PatientID = PatientID
        self.NurseID = NurseID
        self.AssignedFrom = AssignedFrom

    def __str__(self):
        return (f"Assignment ID: {self.AssignmentID}, Patient ID: {self.PatientID}, "
                f"Nurse ID: {self.NurseID}, Assigned From: {self.AssignedFrom}")
