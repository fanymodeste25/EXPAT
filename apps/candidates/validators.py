"""
Custom validators for candidate models
"""
import os
from django.core.exceptions import ValidationError
from django.utils.deconstruct import deconstructible


@deconstructible
class FileValidator:
    """
    Validator for file uploads with size and type restrictions
    """
    def __init__(self, max_size_mb=5, allowed_extensions=None):
        self.max_size_mb = max_size_mb
        self.max_size_bytes = max_size_mb * 1024 * 1024
        self.allowed_extensions = allowed_extensions or []

    def __call__(self, value):
        # Check file size
        if value.size > self.max_size_bytes:
            raise ValidationError(
                f'File size must not exceed {self.max_size_mb}MB. '
                f'Current size: {value.size / (1024 * 1024):.2f}MB'
            )

        # Check file extension
        if self.allowed_extensions:
            ext = os.path.splitext(value.name)[1].lower()
            if ext not in self.allowed_extensions:
                raise ValidationError(
                    f'File type "{ext}" is not allowed. '
                    f'Allowed types: {", ".join(self.allowed_extensions)}'
                )

    def __eq__(self, other):
        return (
            isinstance(other, FileValidator) and
            self.max_size_mb == other.max_size_mb and
            self.allowed_extensions == other.allowed_extensions
        )


# Specific validators for different file types
CVFileValidator = FileValidator(
    max_size_mb=5,
    allowed_extensions=['.pdf', '.doc', '.docx', '.txt']
)

ImageFileValidator = FileValidator(
    max_size_mb=2,
    allowed_extensions=['.jpg', '.jpeg', '.png', '.gif']
)

DocumentFileValidator = FileValidator(
    max_size_mb=10,
    allowed_extensions=['.pdf', '.doc', '.docx', '.txt', '.rtf']
)


def validate_date_range(start_date, end_date, is_current=False):
    """
    Validate that start_date is before end_date
    """
    if not is_current and end_date and start_date:
        if start_date > end_date:
            raise ValidationError('Start date must be before end date.')


def validate_salary_range(min_salary, max_salary):
    """
    Validate that min_salary is less than or equal to max_salary
    """
    if min_salary and max_salary:
        if min_salary > max_salary:
            raise ValidationError(
                'Minimum salary cannot be greater than maximum salary.'
            )
