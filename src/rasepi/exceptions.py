class RasepiApiError(Exception):
    """Exception raised when the Rasepi API returns an error response."""

    def __init__(self, status_code: int, message: str, response_body: str = ""):
        self.status_code = status_code
        self.message = message
        self.response_body = response_body
        super().__init__(f"Rasepi API error ({status_code}): {message}")
