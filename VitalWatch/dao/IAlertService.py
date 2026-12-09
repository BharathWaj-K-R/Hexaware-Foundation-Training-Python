from abc import ABC, abstractmethod


class IAlertService(ABC):
    @abstractmethod
    def GetAllAlerts(self):
        pass

    @abstractmethod
    def AcknowledgeAlert(self, AlertID: int, NurseID: int):
        pass

    @abstractmethod
    def ResolveAlert(self, AlertID: int):
        pass
