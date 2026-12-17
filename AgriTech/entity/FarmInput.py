class FarmInput:
    def __init__(
        self,
        InputID=None,
        InputName=None,
        InputType=None,
        IsRestricted=False,
    ):
        self._InputID = InputID
        self._InputName = InputName
        self._InputType = InputType
        self._IsRestricted = IsRestricted

    @property
    def InputID(self):
        return self._InputID

    @InputID.setter
    def InputID(self, value):
        self._InputID = value
    @property
    def InputName(self):
        return self._InputName

    @InputName.setter
    def InputName(self, value):
        self._InputName = value
    @property
    def InputType(self):
        return self._InputType

    @InputType.setter
    def InputType(self, value):
        self._InputType = value
    @property
    def IsRestricted(self):
        return self._IsRestricted

    @IsRestricted.setter
    def IsRestricted(self, value):
        self._IsRestricted = value

    def ToDictionary(self):
        return {
            "InputID": self._InputID,
            "InputName": self._InputName,
            "InputType": self._InputType,
            "IsRestricted": self._IsRestricted
        }

    def __str__(self):
        Values = ", ".join(
            f"{Name}={Value}"
            for Name, Value in self.ToDictionary().items()
        )
        return f"FarmInput({Values})"

    def __repr__(self):
        Values = ", ".join(
            f"{Name}={Value!r}"
            for Name, Value in self.ToDictionary().items()
        )
        return f"FarmInput({Values})"
