from exception.VitalWatchException import VitalWatchException


class PatientNotFoundException(VitalWatchException):
    """Raised when a requested patient does not exist."""

    def __init__(self, message="Patient was not found", *, patient_id=None):
        self.patient_id = patient_id
        if patient_id is not None:
            message = f"Patient with ID {patient_id} was not found."
        super().__init__(message)
