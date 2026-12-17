from exception.AgriTechException import AgriTechException


class InvalidLifecycleTransitionException(AgriTechException):
    def __init__(self, message="Invalid crop-cycle status transition."):
        super().__init__(message)
