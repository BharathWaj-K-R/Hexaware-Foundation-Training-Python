from exception.AgriTechException import AgriTechException


class ConfigurationException(AgriTechException):
    def __init__(self, message="The application configuration is invalid."):
        super().__init__(message)
