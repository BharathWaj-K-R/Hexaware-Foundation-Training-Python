from exception import (
    AgriTechException,
    InputValidationException,
    RecordNotFoundException,
    OverlappingCropCycleException,
    RestrictedPesticideWindowException,
    ProduceLotQuantityException,
    SaleBelowReservePriceException,
    InvalidLifecycleTransitionException,
    ConfigurationException,
    DatabaseConnectionException,
)


def test_each_expected_exception_inherits_from_agritech_exception():
    ExceptionTypes = (
        InputValidationException,
        RecordNotFoundException,
        OverlappingCropCycleException,
        RestrictedPesticideWindowException,
        ProduceLotQuantityException,
        SaleBelowReservePriceException,
        InvalidLifecycleTransitionException,
        ConfigurationException,
        DatabaseConnectionException,
    )
    assert all(
        issubclass(ExceptionType, AgriTechException)
        for ExceptionType in ExceptionTypes
    )


def test_exception_keeps_message_and_standard_exception_text():
    Error = InputValidationException("Invalid plot area")
    assert Error.Message == "Invalid plot area"
    assert str(Error) == "Invalid plot area"
