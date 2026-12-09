class Ward:
    def __init__(self, WardID, WardName):
        self.WardID = WardID
        self.WardName = WardName

    def __str__(self):
        return f"Ward ID: {self.WardID}, Ward Name: {self.WardName}"
