from abc import ABC, abstractmethod
from entity.Device import Device


class IDeviceService(ABC):
    @abstractmethod
    def AssignDevice(self, Device):
        pass

    @abstractmethod
    def GetDeviceById(self, DeviceID: int):
        pass

    @abstractmethod
    def GetAllDevices(self):
        pass
