class ApiError(Exception):
    """Base API error with HTTP status and optional payload."""

    def __init__(self, status_code: int, message: str = "", payload: dict | None = None):
        super().__init__(f"HTTP {status_code}: {message}")
        self.status_code = status_code
        self.message = message
        self.payload = payload or {}


class NotFoundError(ApiError):
    """404 Not Found"""

    def __init__(self, message: str = "Resource not found", payload: dict | None = None):
        super().__init__(404, message, payload)


class ValidationError(ApiError):
    """400 Bad Request / validation issue"""

    def __init__(self, message: str = "Validation error", payload: dict | None = None):
        super().__init__(400, message, payload)


class UnauthorizedError(ApiError):
    """401 Unauthorized"""

    def __init__(self, message: str = "Unauthorized", payload: dict | None = None):
        super().__init__(401, message, payload)
