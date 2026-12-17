from exception.AgriTechException import AgriTechException


class InputValidationException(AgriTechException):
    def __init__(self, message="Invalid input value provided."):
        super().__init__(message)
