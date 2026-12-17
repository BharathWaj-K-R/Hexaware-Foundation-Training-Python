from exception.AgriTechException import AgriTechException


class ProduceLotQuantityException(AgriTechException):
    def __init__(
        self,
        message="Total produce lots cannot exceed harvested quantity.",
    ):
        super().__init__(message)
