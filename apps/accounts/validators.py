"""
Custom validators for account models
"""
import re
from django.core.exceptions import ValidationError


def validate_phone_number(value):
    """
    Validate phone number format
    Accepts international format: +[country code][number]
    Examples: +33612345678, +1234567890
    """
    if not value:
        return

    # Remove spaces and dashes for validation
    cleaned = value.replace(' ', '').replace('-', '')

    # Check for international format
    pattern = r'^\+?[1-9]\d{1,14}$'
    if not re.match(pattern, cleaned):
        raise ValidationError(
            'Phone number must be in international format (e.g., +33612345678). '
            'Only digits, spaces, dashes, and a leading + are allowed.'
        )

    # Check minimum length
    if len(cleaned.replace('+', '')) < 7:
        raise ValidationError(
            'Phone number is too short. Must be at least 7 digits.'
        )

    # Check maximum length
    if len(cleaned.replace('+', '')) > 15:
        raise ValidationError(
            'Phone number is too long. Must not exceed 15 digits.'
        )
