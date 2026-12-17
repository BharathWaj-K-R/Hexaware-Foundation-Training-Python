from exception.AgriTechException import AgriTechException


class RecordNotFoundException(AgriTechException):
    def __init__(self, message="Requested record was not found."):
        super().__init__(message)
