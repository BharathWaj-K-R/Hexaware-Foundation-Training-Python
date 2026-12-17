from abc import ABC, abstractmethod


class IAgriTechService(ABC):

    @abstractmethod
    def RegisterFarmer(self, Farmer, PerformedBy=None):
        raise NotImplementedError

    @abstractmethod
    def RegisterPlot(self, Plot, PerformedBy=None):
        raise NotImplementedError

    @abstractmethod
    def RegisterCrop(self, Crop, PerformedBy=None):
        raise NotImplementedError

    @abstractmethod
    def PlanCropCycle(
        self, PlotID, CropID, StartDate, ExpectedHarvestDate, PerformedBy=None
    ):
        raise NotImplementedError

    @abstractmethod
    def SowCropCycle(self, CycleID, PerformedBy=None):
        raise NotImplementedError

    @abstractmethod
    def LogInputUsage(self, Usage, PerformedBy=None):
        raise NotImplementedError

    @abstractmethod
    def RecordHarvest(
        self, CycleID, HarvestedQuantity, ActualHarvestDate, PerformedBy=None
    ):
        raise NotImplementedError

    @abstractmethod
    def CreateProduceLot(self, Lot, PerformedBy=None):
        raise NotImplementedError

    @abstractmethod
    def RegisterBuyer(self, Buyer, PerformedBy=None):
        raise NotImplementedError

    @abstractmethod
    def RecordSale(self, Sale, PerformedBy=None):
        raise NotImplementedError

    @abstractmethod
    def GetCropCycleProfit(self, CycleID):
        raise NotImplementedError

    @abstractmethod
    def ReportYieldPerAcre(self):
        raise NotImplementedError

    @abstractmethod
    def ReportCostVsRevenue(self):
        raise NotImplementedError

    @abstractmethod
    def ReportMostProfitableCrops(self):
        raise NotImplementedError

    @abstractmethod
    def ListRecords(self, TableName, Limit=50):
        raise NotImplementedError

    @abstractmethod
    def GetRecentActivityLogs(self, Limit=50):
        raise NotImplementedError

    @abstractmethod
    def GetActivityLogsByRecordID(self, RecordID):
        raise NotImplementedError

    @abstractmethod
    def GetActivityLogsByDateRange(self, StartDate, EndDate):
        raise NotImplementedError

    @abstractmethod
    def GetActivityCounts(self):
        raise NotImplementedError
