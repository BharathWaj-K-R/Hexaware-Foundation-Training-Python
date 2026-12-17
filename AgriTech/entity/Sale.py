class Sale:
    def __init__(
        self,
        SaleID=None,
        LotID=None,
        BuyerID=None,
        Quantity=None,
        SalePrice=None,
        CommissionRate=None,
        CommissionAmount=None,
        SoldAt=None,
    ):
        self._SaleID = SaleID
        self._LotID = LotID
        self._BuyerID = BuyerID
        self._Quantity = Quantity
        self._SalePrice = SalePrice
        self._CommissionRate = CommissionRate
        self._CommissionAmount = CommissionAmount
        self._SoldAt = SoldAt

    @property
    def SaleID(self):
        return self._SaleID

    @SaleID.setter
    def SaleID(self, value):
        self._SaleID = value
    @property
    def LotID(self):
        return self._LotID

    @LotID.setter
    def LotID(self, value):
        self._LotID = value
    @property
    def BuyerID(self):
        return self._BuyerID

    @BuyerID.setter
    def BuyerID(self, value):
        self._BuyerID = value
    @property
    def Quantity(self):
        return self._Quantity

    @Quantity.setter
    def Quantity(self, value):
        self._Quantity = value
    @property
    def SalePrice(self):
        return self._SalePrice

    @SalePrice.setter
    def SalePrice(self, value):
        self._SalePrice = value
    @property
    def CommissionRate(self):
        return self._CommissionRate

    @CommissionRate.setter
    def CommissionRate(self, value):
        self._CommissionRate = value
    @property
    def CommissionAmount(self):
        return self._CommissionAmount

    @CommissionAmount.setter
    def CommissionAmount(self, value):
        self._CommissionAmount = value
    @property
    def SoldAt(self):
        return self._SoldAt

    @SoldAt.setter
    def SoldAt(self, value):
        self._SoldAt = value

    def ToDictionary(self):
        return {
            "SaleID": self._SaleID,
            "LotID": self._LotID,
            "BuyerID": self._BuyerID,
            "Quantity": self._Quantity,
            "SalePrice": self._SalePrice,
            "CommissionRate": self._CommissionRate,
            "CommissionAmount": self._CommissionAmount,
            "SoldAt": self._SoldAt
        }

    def __str__(self):
        Values = ", ".join(
            f"{Name}={Value}"
            for Name, Value in self.ToDictionary().items()
        )
        return f"Sale({Values})"

    def __repr__(self):
        Values = ", ".join(
            f"{Name}={Value!r}"
            for Name, Value in self.ToDictionary().items()
        )
        return f"Sale({Values})"
