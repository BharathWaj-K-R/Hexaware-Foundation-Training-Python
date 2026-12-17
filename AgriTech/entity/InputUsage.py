class InputUsage:
    def __init__(
        self,
        UsageID=None,
        CycleID=None,
        InputID=None,
        Quantity=None,
        Cost=None,
        UsageDate=None,
    ):
        self._UsageID = UsageID
        self._CycleID = CycleID
        self._InputID = InputID
        self._Quantity = Quantity
        self._Cost = Cost
        self._UsageDate = UsageDate

    @property
    def UsageID(self):
        return self._UsageID

    @UsageID.setter
    def UsageID(self, value):
        self._UsageID = value
    @property
    def CycleID(self):
        return self._CycleID

    @CycleID.setter
    def CycleID(self, value):
        self._CycleID = value
    @property
    def InputID(self):
        return self._InputID

    @InputID.setter
    def InputID(self, value):
        self._InputID = value
    @property
    def Quantity(self):
        return self._Quantity

    @Quantity.setter
    def Quantity(self, value):
        self._Quantity = value
    @property
    def Cost(self):
        return self._Cost

    @Cost.setter
    def Cost(self, value):
        self._Cost = value
    @property
    def UsageDate(self):
        return self._UsageDate

    @UsageDate.setter
    def UsageDate(self, value):
        self._UsageDate = value

    def ToDictionary(self):
        return {
            "UsageID": self._UsageID,
            "CycleID": self._CycleID,
            "InputID": self._InputID,
            "Quantity": self._Quantity,
            "Cost": self._Cost,
            "UsageDate": self._UsageDate
        }

    def __str__(self):
        Values = ", ".join(
            f"{Name}={Value}"
            for Name, Value in self.ToDictionary().items()
        )
        return f"InputUsage({Values})"

    def __repr__(self):
        Values = ", ".join(
            f"{Name}={Value!r}"
            for Name, Value in self.ToDictionary().items()
        )
        return f"InputUsage({Values})"
