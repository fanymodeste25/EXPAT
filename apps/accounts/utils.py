"""
Utility functions for accounts app
"""
import secrets
from datetime import timedelta
from django.utils import timezone
from django.core.cache import cache
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string


def generate_token(length=32):
    """Generate a secure random token"""
    return secrets.token_urlsafe(length)


def create_verification_token(user, token_type='email_verification'):
    """
    Create a verification token and store it in cache
    token_type can be 'email_verification' or 'password_reset'
    """
    token = generate_token()
    cache_key = f'{token_type}:{token}'

    # Store user_id in cache with 24-hour expiration
    timeout = 86400  # 24 hours
    cache.set(cache_key, user.id, timeout)

    return token


def verify_token(token, token_type='email_verification'):
    """
    Verify a token and return the associated user_id
    Returns None if token is invalid or expired
    """
    cache_key = f'{token_type}:{token}'
    user_id = cache.get(cache_key)

    if user_id:
        # Delete token after use (one-time use)
        cache.delete(cache_key)
        return user_id

    return None


def send_verification_email(user, request=None):
    """Send email verification email"""
    token = create_verification_token(user, 'email_verification')

    # Build verification URL
    frontend_url = settings.get('FRONTEND_URL', 'http://localhost:3000')
    verification_url = f'{frontend_url}/verify-email?token={token}'

    # Email context
    context = {
        'user': user,
        'verification_url': verification_url,
        'site_name': 'EXPAT Recruitment Platform',
    }

    # Send email
    subject = 'Verify your email address'
    message = f'''
    Hi {user.first_name or user.username},

    Thank you for registering with EXPAT Recruitment Platform.

    Please verify your email address by clicking the link below:
    {verification_url}

    This link will expire in 24 hours.

    If you didn't create an account, please ignore this email.

    Best regards,
    EXPAT Team
    '''

    send_mail(
        subject,
        message,
        settings.EMAIL_HOST_USER or 'noreply@expat-platform.com',
        [user.email],
        fail_silently=False,
    )

    return token


def send_password_reset_email(user):
    """Send password reset email"""
    token = create_verification_token(user, 'password_reset')

    # Build reset URL
    frontend_url = getattr(settings, 'FRONTEND_URL', 'http://localhost:3000')
    reset_url = f'{frontend_url}/reset-password?token={token}'

    # Email context
    context = {
        'user': user,
        'reset_url': reset_url,
        'site_name': 'EXPAT Recruitment Platform',
    }

    # Send email
    subject = 'Reset your password'
    message = f'''
    Hi {user.first_name or user.username},

    You requested to reset your password for your EXPAT account.

    Please reset your password by clicking the link below:
    {reset_url}

    This link will expire in 24 hours.

    If you didn't request a password reset, please ignore this email or contact support if you're concerned.

    Best regards,
    EXPAT Team
    '''

    send_mail(
        subject,
        message,
        getattr(settings, 'EMAIL_HOST_USER', 'noreply@expat-platform.com') or 'noreply@expat-platform.com',
        [user.email],
        fail_silently=False,
    )

    return token
