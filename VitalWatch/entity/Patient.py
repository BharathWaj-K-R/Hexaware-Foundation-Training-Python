class Patient:
    def __init__(self, PatientID, FirstName, LastName, WardID, Status="Active"):
        self.PatientID = PatientID
        self.FirstName = FirstName
        self.LastName = LastName
        self.WardID = WardID
        self.Status = Status

    def __str__(self):
        return (f"Patient ID: {self.PatientID}, Name: {self.FirstName} "
                f"{self.LastName}, Ward ID: {self.WardID}, Status: {self.Status}")
