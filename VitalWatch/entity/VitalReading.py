from datetime import datetime


class VitalReading:
    VALID_TYPES = ("HeartRate", "SpO2", "Temperature")

    def __init__(self, ReadingID, DeviceID, VitalType, ReadingValue,
                 RecordedAt=None, PatientID=None, Source="MANUAL"):
        self.ReadingID = ReadingID
        self.DeviceID = DeviceID
        self.VitalType = VitalType
        self.ReadingValue = float(ReadingValue)
        self.RecordedAt = RecordedAt or datetime.now().replace(microsecond=0)
        self.PatientID = PatientID
        self.Source = Source

    def Validate(self):
        if self.VitalType not in self.VALID_TYPES:
            raise ValueError(f"VitalType must be one of {', '.join(self.VALID_TYPES)}")
        if self.ReadingValue <= 0:
            raise ValueError("ReadingValue must be greater than zero.")
        if self.VitalType == "HeartRate" and not 20 <= self.ReadingValue <= 250:
            raise ValueError("Heart rate must be between 20 and 250 bpm.")
        if self.VitalType == "SpO2" and not 50 <= self.ReadingValue <= 100:
            raise ValueError("SpO2 must be between 50 and 100 percent.")
        if self.VitalType == "Temperature" and not 25 <= self.ReadingValue <= 45:
            raise ValueError("Temperature must be between 25 and 45 Celsius.")

    def __str__(self):
        return (f"Reading ID: {self.ReadingID}, Device ID: {self.DeviceID}, "
                f"{self.VitalType}: {self.ReadingValue}, Recorded: {self.RecordedAt}")
