from exception.AgriTechException import AgriTechException


class OverlappingCropCycleException(AgriTechException):
    def __init__(
        self,
        message="A plot already has a crop cycle overlapping this date range.",
    ):
        super().__init__(message)
