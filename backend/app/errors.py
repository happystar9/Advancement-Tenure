class HttpError(Exception):
    def __init__(self, status_code, message):
        super().__init__(message)
        self.status_code = status_code


class ValidationError(Exception):
    """Input that breaks a rule. Raised from lib/ code that should not know about HTTP; the API returns it as a 400."""
