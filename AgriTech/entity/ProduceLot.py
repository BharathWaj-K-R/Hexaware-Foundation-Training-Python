class ProduceLot:
    def __init__(
        self,
        LotID=None,
        CycleID=None,
        LotCode=None,
        Quantity=None,
        AvailableQuantity=None,
        ReservePrice=None,
        CreatedAt=None,
    ):
        self._LotID = LotID
        self._CycleID = CycleID
        self._LotCode = LotCode
        self._Quantity = Quantity
        self._AvailableQuantity = AvailableQuantity
        self._ReservePrice = ReservePrice
        self._CreatedAt = CreatedAt

    @property
    def LotID(self):
        return self._LotID

    @LotID.setter
    def LotID(self, value):
        self._LotID = value
    @property
    def CycleID(self):
        return self._CycleID

    @CycleID.setter
    def CycleID(self, value):
        self._CycleID = value
    @property
    def LotCode(self):
        return self._LotCode

    @LotCode.setter
    def LotCode(self, value):
        self._LotCode = value
    @property
    def Quantity(self):
        return self._Quantity

    @Quantity.setter
    def Quantity(self, value):
        self._Quantity = value
    @property
    def AvailableQuantity(self):
        return self._AvailableQuantity

    @AvailableQuantity.setter
    def AvailableQuantity(self, value):
        self._AvailableQuantity = value
    @property
    def ReservePrice(self):
        return self._ReservePrice

    @ReservePrice.setter
    def ReservePrice(self, value):
        self._ReservePrice = value
    @property
    def CreatedAt(self):
        return self._CreatedAt

    @CreatedAt.setter
    def CreatedAt(self, value):
        self._CreatedAt = value

    def ToDictionary(self):
        return {
            "LotID": self._LotID,
            "CycleID": self._CycleID,
            "LotCode": self._LotCode,
            "Quantity": self._Quantity,
            "AvailableQuantity": self._AvailableQuantity,
            "ReservePrice": self._ReservePrice,
            "CreatedAt": self._CreatedAt
        }

    def __str__(self):
        Values = ", ".join(
            f"{Name}={Value}"
            for Name, Value in self.ToDictionary().items()
        )
        return f"ProduceLot({Values})"

    def __repr__(self):
        Values = ", ".join(
            f"{Name}={Value!r}"
            for Name, Value in self.ToDictionary().items()
        )
        return f"ProduceLot({Values})"
