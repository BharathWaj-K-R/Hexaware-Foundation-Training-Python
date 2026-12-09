from abc import ABC, abstractmethod


class ICareTeamService(ABC):
    @abstractmethod
    def AssignNurse(self, PatientID: int, NurseID: int):
        pass

    @abstractmethod
    def GetAssignments(self, PatientID: int):
        pass
