"""
Candidate profile models
"""
from django.db import models
from django.contrib.postgres.fields import ArrayField
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from apps.accounts.models import User
from .validators import CVFileValidator, validate_date_range, validate_salary_range


class Candidate(models.Model):
    """
    Extended profile for candidates/expatriates
    """
    AVAILABILITY_CHOICES = [
        ('immediate', 'Immediate'),
        ('2_weeks', 'Within 2 weeks'),
        ('1_month', 'Within 1 month'),
        ('3_months', 'Within 3 months'),
        ('flexible', 'Flexible'),
    ]

    RELOCATION_STATUS_CHOICES = [
        ('ready', 'Ready to relocate'),
        ('need_visa', 'Need visa sponsorship'),
        ('conditional', 'Conditional on offer'),
        ('already_abroad', 'Already living abroad'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='candidate_profile'
    )

    # Personal Information
    date_of_birth = models.DateField(null=True, blank=True)
    nationality = models.CharField(max_length=100)
    current_country = models.CharField(max_length=100)
    current_city = models.CharField(max_length=100, blank=True, null=True)

    # Professional Information
    title = models.CharField(max_length=200)
    bio = models.TextField(blank=True, null=True)
    years_of_experience = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(50)]
    )

    # CV and Documents
    cv_file = models.FileField(
        upload_to='cvs/',
        blank=True,
        null=True,
        validators=[CVFileValidator],
        help_text='Upload your CV (PDF, DOC, DOCX, or TXT, max 5MB)'
    )
    cv_text = models.TextField(blank=True, null=True)  # Extracted text for NLP
    cover_letter = models.TextField(blank=True, null=True)
    portfolio_url = models.URLField(blank=True, null=True)

    # Skills (stored as JSON for flexibility)
    skills = models.JSONField(default=list, blank=True)
    languages = models.JSONField(default=list, blank=True)  # [{"language": "English", "level": "Native"}, ...]
    certifications = models.JSONField(default=list, blank=True)

    # Preferences
    desired_countries = models.JSONField(default=list, blank=True)  # List of country codes
    desired_roles = models.JSONField(default=list, blank=True)
    desired_industries = models.JSONField(default=list, blank=True)
    min_salary_expectation = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )
    max_salary_expectation = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )
    salary_currency = models.CharField(max_length=3, default='USD')

    # Relocation
    availability = models.CharField(
        max_length=20,
        choices=AVAILABILITY_CHOICES,
        default='flexible'
    )
    relocation_status = models.CharField(
        max_length=20,
        choices=RELOCATION_STATUS_CHOICES,
        default='ready'
    )
    has_passport = models.BooleanField(default=True)
    visa_sponsorship_needed = models.BooleanField(default=False)

    # Profile Status
    is_actively_looking = models.BooleanField(default=True)
    is_visible_to_recruiters = models.BooleanField(default=True)
    profile_completeness = models.IntegerField(default=0)  # 0-100%

    # Embeddings for AI matching (stored as JSON array)
    skills_embedding = models.JSONField(null=True, blank=True)
    profile_embedding = models.JSONField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'candidates'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['current_country']),
            models.Index(fields=['is_actively_looking', 'is_visible_to_recruiters']),
            models.Index(fields=['-created_at']),
        ]

    def __str__(self):
        return f"{self.user.full_name} - {self.title}"

    def clean(self):
        """Validate model fields"""
        super().clean()
        # Validate salary range
        validate_salary_range(
            self.min_salary_expectation,
            self.max_salary_expectation
        )

    def calculate_profile_completeness(self):
        """Calculate profile completeness percentage"""
        fields = [
            self.date_of_birth,
            self.nationality,
            self.current_country,
            self.title,
            self.bio,
            self.cv_file,
            bool(self.skills),
            bool(self.languages),
            bool(self.desired_countries),
            bool(self.desired_roles),
        ]
        filled = sum(1 for field in fields if field)
        self.profile_completeness = int((filled / len(fields)) * 100)
        self.save(update_fields=['profile_completeness'])
        return self.profile_completeness


class Experience(models.Model):
    """
    Work experience entries for candidates
    """
    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.CASCADE,
        related_name='experiences'
    )
    company = models.CharField(max_length=200)
    title = models.CharField(max_length=200)
    location = models.CharField(max_length=200, blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    is_current = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'candidate_experiences'
        ordering = ['-start_date']

    def clean(self):
        """Validate model fields"""
        super().clean()
        # Validate date range
        validate_date_range(self.start_date, self.end_date, self.is_current)

    def __str__(self):
        return f"{self.candidate.user.full_name} - {self.title} at {self.company}"


class Education(models.Model):
    """
    Education entries for candidates
    """
    DEGREE_CHOICES = [
        ('high_school', 'High School'),
        ('associate', 'Associate Degree'),
        ('bachelor', 'Bachelor Degree'),
        ('master', 'Master Degree'),
        ('phd', 'PhD'),
        ('other', 'Other'),
    ]

    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.CASCADE,
        related_name='education'
    )
    institution = models.CharField(max_length=200)
    degree = models.CharField(max_length=20, choices=DEGREE_CHOICES)
    field_of_study = models.CharField(max_length=200)
    location = models.CharField(max_length=200, blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    is_current = models.BooleanField(default=False)
    grade = models.CharField(max_length=50, blank=True, null=True)
    description = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'candidate_education'
        ordering = ['-start_date']

    def clean(self):
        """Validate model fields"""
        super().clean()
        # Validate date range
        validate_date_range(self.start_date, self.end_date, self.is_current)

    def __str__(self):
        return f"{self.candidate.user.full_name} - {self.degree} in {self.field_of_study}"


class CandidatePreference(models.Model):
    """
    Job alert preferences for candidates
    """
    candidate = models.OneToOneField(
        Candidate,
        on_delete=models.CASCADE,
        related_name='preferences'
    )

    # Notification preferences
    email_notifications = models.BooleanField(default=True)
    sms_notifications = models.BooleanField(default=False)
    push_notifications = models.BooleanField(default=True)

    # Frequency
    notification_frequency = models.CharField(
        max_length=20,
        choices=[
            ('real_time', 'Real-time'),
            ('daily', 'Daily digest'),
            ('weekly', 'Weekly digest'),
            ('never', 'Never'),
        ],
        default='daily'
    )

    # Matching preferences
    auto_apply = models.BooleanField(default=False)
    minimum_match_score = models.IntegerField(
        default=70,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'candidate_preferences'

    def __str__(self):
        return f"Preferences for {self.candidate.user.full_name}"
