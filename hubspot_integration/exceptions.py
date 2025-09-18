"""
Custom exceptions for the HubSpot integration.
"""

class HubSpotError(Exception):
    """Base exception for all HubSpot API errors."""
    pass

class HubSpotAuthenticationError(HubSpotError):
    """Raised when there's an authentication error with the HubSpot API."""
    pass

class HubSpotRateLimitError(HubSpotError):
    """Raised when the HubSpot API rate limit is exceeded."""
    pass

class HubSpotNotFoundError(HubSpotError):
    """Raised when a requested resource is not found in HubSpot."""
    pass

class HubSpotValidationError(HubSpotError):
    """Raised when there's a validation error with the request data."""
    pass

class HubSpotServerError(HubSpotError):
    """Raised when there's a server-side error in the HubSpot API."""
    pass
