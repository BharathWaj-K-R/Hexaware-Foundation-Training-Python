class Alert:
    def __init__(self, AlertID, PatientID, Severity, TriggeredAt,
                 Status="Open", AcknowledgedBy=None, AcknowledgedAt=None):
        self.AlertID = AlertID
        self.PatientID = PatientID
        self.Severity = Severity
        self.TriggeredAt = TriggeredAt
        self.Status = Status
        self.AcknowledgedBy = AcknowledgedBy
        self.AcknowledgedAt = AcknowledgedAt

    def __str__(self):
        return (f"Alert ID: {self.AlertID}, Patient ID: {self.PatientID}, "
                f"Severity: {self.Severity}, Status: {self.Status}, "
                f"Triggered: {self.TriggeredAt}")
