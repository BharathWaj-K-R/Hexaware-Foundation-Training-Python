class Farmer:
    def __init__(
        self,
        FarmerID=None,
        Name=None,
        Phone=None,
        Email=None,
        Address=None,
    ):
        self._FarmerID = FarmerID
        self._Name = Name
        self._Phone = Phone
        self._Email = Email
        self._Address = Address

    @property
    def FarmerID(self):
        return self._FarmerID

    @FarmerID.setter
    def FarmerID(self, value):
        self._FarmerID = value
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
            "FarmerID": self._FarmerID,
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
        return f"Farmer({Values})"

    def __repr__(self):
        Values = ", ".join(
            f"{Name}={Value!r}"
            for Name, Value in self.ToDictionary().items()
        )
        return f"Farmer({Values})"
