class Device:
    VALID_TYPES = ("HeartRateMonitor", "PulseOximeter", "TemperatureSensor")
    VALID_STATUSES = ("Active", "Inactive", "Maintenance")

    def __init__(self, DeviceID, PatientID, DeviceType, Status="Active"):
        self.DeviceID = DeviceID
        self.PatientID = PatientID
        self.DeviceType = DeviceType
        self.Status = Status

    def Validate(self):
        if self.DeviceType not in self.VALID_TYPES:
            raise ValueError(f"DeviceType must be one of {', '.join(self.VALID_TYPES)}")
        if self.Status not in self.VALID_STATUSES:
            raise ValueError(f"Status must be one of {', '.join(self.VALID_STATUSES)}")

    def __str__(self):
        return (f"Device ID: {self.DeviceID}, Patient ID: {self.PatientID}, "
                f"Type: {self.DeviceType}, Status: {self.Status}")
