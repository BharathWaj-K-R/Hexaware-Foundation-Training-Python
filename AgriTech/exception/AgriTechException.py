class AgriTechException(Exception):

    def __init__(self, message="An AgriTech application error occurred."):
        self.Message = str(message)
        super().__init__(self.Message)
