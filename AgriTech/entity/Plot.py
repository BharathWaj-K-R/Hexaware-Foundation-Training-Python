class Plot:
    def __init__(
        self,
        PlotID=None,
        FarmerID=None,
        PlotName=None,
        Location=None,
        AreaAcres=None,
        SoilType=None,
    ):
        self._PlotID = PlotID
        self._FarmerID = FarmerID
        self._PlotName = PlotName
        self._Location = Location
        self._AreaAcres = AreaAcres
        self._SoilType = SoilType

    @property
    def PlotID(self):
        return self._PlotID

    @PlotID.setter
    def PlotID(self, value):
        self._PlotID = value
    @property
    def FarmerID(self):
        return self._FarmerID

    @FarmerID.setter
    def FarmerID(self, value):
        self._FarmerID = value
    @property
    def PlotName(self):
        return self._PlotName

    @PlotName.setter
    def PlotName(self, value):
        self._PlotName = value
    @property
    def Location(self):
        return self._Location

    @Location.setter
    def Location(self, value):
        self._Location = value
    @property
    def AreaAcres(self):
        return self._AreaAcres

    @AreaAcres.setter
    def AreaAcres(self, value):
        self._AreaAcres = value
    @property
    def SoilType(self):
        return self._SoilType

    @SoilType.setter
    def SoilType(self, value):
        self._SoilType = value

    def ToDictionary(self):
        return {
            "PlotID": self._PlotID,
            "FarmerID": self._FarmerID,
            "PlotName": self._PlotName,
            "Location": self._Location,
            "AreaAcres": self._AreaAcres,
            "SoilType": self._SoilType
        }

    def __str__(self):
        Values = ", ".join(
            f"{Name}={Value}"
            for Name, Value in self.ToDictionary().items()
        )
        return f"Plot({Values})"

    def __repr__(self):
        Values = ", ".join(
            f"{Name}={Value!r}"
            for Name, Value in self.ToDictionary().items()
        )
        return f"Plot({Values})"
