from exception.AgriTechException import AgriTechException


class RestrictedPesticideWindowException(AgriTechException):
    def __init__(
        self,
        message=(
            "Restricted pesticide use is prohibited within 14 days "
            "before harvest."
        ),
    ):
        super().__init__(message)
