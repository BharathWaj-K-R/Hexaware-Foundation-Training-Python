class CropCycle:
    def __init__(
        self,
        CycleID=None,
        PlotID=None,
        CropID=None,
        StartDate=None,
        ExpectedHarvestDate=None,
        ActualHarvestDate=None,
        HarvestedQuantity=0,
        Status="Planned",
    ):
        self._CycleID = CycleID
        self._PlotID = PlotID
        self._CropID = CropID
        self._StartDate = StartDate
        self._ExpectedHarvestDate = ExpectedHarvestDate
        self._ActualHarvestDate = ActualHarvestDate
        self._HarvestedQuantity = HarvestedQuantity
        self._Status = Status

    @property
    def CycleID(self):
        return self._CycleID

    @CycleID.setter
    def CycleID(self, value):
        self._CycleID = value
    @property
    def PlotID(self):
        return self._PlotID

    @PlotID.setter
    def PlotID(self, value):
        self._PlotID = value
    @property
    def CropID(self):
        return self._CropID

    @CropID.setter
    def CropID(self, value):
        self._CropID = value
    @property
    def StartDate(self):
        return self._StartDate

    @StartDate.setter
    def StartDate(self, value):
        self._StartDate = value
    @property
    def ExpectedHarvestDate(self):
        return self._ExpectedHarvestDate

    @ExpectedHarvestDate.setter
    def ExpectedHarvestDate(self, value):
        self._ExpectedHarvestDate = value
    @property
    def ActualHarvestDate(self):
        return self._ActualHarvestDate

    @ActualHarvestDate.setter
    def ActualHarvestDate(self, value):
        self._ActualHarvestDate = value
    @property
    def HarvestedQuantity(self):
        return self._HarvestedQuantity

    @HarvestedQuantity.setter
    def HarvestedQuantity(self, value):
        self._HarvestedQuantity = value
    @property
    def Status(self):
        return self._Status

    @Status.setter
    def Status(self, value):
        self._Status = value

    def ToDictionary(self):
        return {
            "CycleID": self._CycleID,
            "PlotID": self._PlotID,
            "CropID": self._CropID,
            "StartDate": self._StartDate,
            "ExpectedHarvestDate": self._ExpectedHarvestDate,
            "ActualHarvestDate": self._ActualHarvestDate,
            "HarvestedQuantity": self._HarvestedQuantity,
            "Status": self._Status
        }

    def __str__(self):
        Values = ", ".join(
            f"{Name}={Value}"
            for Name, Value in self.ToDictionary().items()
        )
        return f"CropCycle({Values})"

    def __repr__(self):
        Values = ", ".join(
            f"{Name}={Value!r}"
            for Name, Value in self.ToDictionary().items()
        )
        return f"CropCycle({Values})"
