from abc import ABC, abstractmethod
from entity.VitalReading import VitalReading


class IMonitoringService(ABC):
    @abstractmethod
    def RecordVitalReading(self, VitalReading):
        pass

    @abstractmethod
    def GetReadingsForPatient(self, PatientID: int, Limit: int = 50):
        pass

    @abstractmethod
    def CalculateEarlyWarningScore(self, PatientID: int):
        pass
