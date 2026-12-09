from exception.VitalWatchException import VitalWatchException


class MonitoringException(VitalWatchException):
    """Raised when live monitoring cannot complete an operation."""

    def __init__(self, message="Live monitoring failed", *, patient_id=None, device_id=None):
        self.patient_id = patient_id
        self.device_id = device_id
        context = []
        if patient_id is not None:
            context.append(f"patient_id={patient_id}")
        if device_id is not None:
            context.append(f"device_id={device_id}")
        if context:
            message = f"{message} ({', '.join(context)})"
        super().__init__(message)
