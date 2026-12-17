from exception.AgriTechException import AgriTechException


class SaleBelowReservePriceException(AgriTechException):
    def __init__(
        self,
        message="Sale price cannot be lower than reserve price.",
    ):
        super().__init__(message)
