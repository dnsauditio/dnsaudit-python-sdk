class DNSAuditError(Exception):
    """Base exception for all DNSAudit errors."""
    pass

class AuthenticationError(DNSAuditError):
    """Raised when the API key is missing or invalid."""
    pass

class RateLimitError(DNSAuditError):
    """Raised when the daily rate limit is exceeded."""
    pass

class APIError(DNSAuditError):
    """Raised when the API returns an unexpected error."""
    def __init__(self, message: str, status_code: int = None, payload: dict = None):
        super().__init__(message)
        self.status_code = status_code
        self.payload = payload or {}
