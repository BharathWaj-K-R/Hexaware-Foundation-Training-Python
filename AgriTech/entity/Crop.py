class Crop:
    def __init__(
        self,
        CropID=None,
        CropName=None,
        Variety=None,
        DurationDays=None,
    ):
        self._CropID = CropID
        self._CropName = CropName
        self._Variety = Variety
        self._DurationDays = DurationDays

    @property
    def CropID(self):
        return self._CropID

    @CropID.setter
    def CropID(self, value):
        self._CropID = value
    @property
    def CropName(self):
        return self._CropName

    @CropName.setter
    def CropName(self, value):
        self._CropName = value
    @property
    def Variety(self):
        return self._Variety

    @Variety.setter
    def Variety(self, value):
        self._Variety = value
    @property
    def DurationDays(self):
        return self._DurationDays

    @DurationDays.setter
    def DurationDays(self, value):
        self._DurationDays = value

    def ToDictionary(self):
        return {
            "CropID": self._CropID,
            "CropName": self._CropName,
            "Variety": self._Variety,
            "DurationDays": self._DurationDays
        }

    def __str__(self):
        Values = ", ".join(
            f"{Name}={Value}"
            for Name, Value in self.ToDictionary().items()
        )
        return f"Crop({Values})"

    def __repr__(self):
        Values = ", ".join(
            f"{Name}={Value!r}"
            for Name, Value in self.ToDictionary().items()
        )
        return f"Crop({Values})"
