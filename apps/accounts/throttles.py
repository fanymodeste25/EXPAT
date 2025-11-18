"""
Custom throttle classes for authentication endpoints
"""
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle


class LoginRateThrottle(AnonRateThrottle):
    """
    Throttle for login attempts to prevent brute force attacks
    """
    scope = 'login'


class RegisterRateThrottle(AnonRateThrottle):
    """
    Throttle for registration to prevent spam
    """
    scope = 'register'


class PasswordResetRateThrottle(AnonRateThrottle):
    """
    Throttle for password reset requests
    """
    scope = 'password_reset'


class PasswordChangeRateThrottle(UserRateThrottle):
    """
    Throttle for password change attempts
    """
    scope = 'password_change'
