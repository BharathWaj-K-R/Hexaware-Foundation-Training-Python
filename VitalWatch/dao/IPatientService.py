from abc import ABC, abstractmethod
from entity.Patient import Patient


class IPatientService(ABC):
    @abstractmethod
    def RegisterPatient(self, Patient):
        pass

    @abstractmethod
    def GetPatientById(self, PatientID: int):
        pass

    @abstractmethod
    def GetAllPatients(self):
        pass
