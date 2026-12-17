class Buyer:
    def __init__(
        self,
        BuyerID=None,
        Name=None,
        Phone=None,
        Email=None,
        Address=None,
    ):
        self._BuyerID = BuyerID
        self._Name = Name
        self._Phone = Phone
        self._Email = Email
        self._Address = Address

    @property
    def BuyerID(self):
        return self._BuyerID

    @BuyerID.setter
    def BuyerID(self, value):
        self._BuyerID = value
    @property
    def Name(self):
        return self._Name

    @Name.setter
    def Name(self, value):
        self._Name = value
    @property
    def Phone(self):
        return self._Phone

    @Phone.setter
    def Phone(self, value):
        self._Phone = value
    @property
    def Email(self):
        return self._Email

    @Email.setter
    def Email(self, value):
        self._Email = value
    @property
    def Address(self):
        return self._Address

    @Address.setter
    def Address(self, value):
        self._Address = value

    def ToDictionary(self):
        return {
            "BuyerID": self._BuyerID,
            "Name": self._Name,
            "Phone": self._Phone,
            "Email": self._Email,
            "Address": self._Address
        }

    def __str__(self):
        Values = ", ".join(
            f"{Name}={Value}"
            for Name, Value in self.ToDictionary().items()
        )
        return f"Buyer({Values})"

    def __repr__(self):
        Values = ", ".join(
            f"{Name}={Value!r}"
            for Name, Value in self.ToDictionary().items()
        )
        return f"Buyer({Values})"
