"""
Job posting and application models
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.recruiters.models import Recruiter
from apps.candidates.models import Candidate
from apps.candidates.validators import validate_salary_range


class Job(models.Model):
    """
    Job postings from recruiters
    """
    JOB_TYPE_CHOICES = [
        ('full_time', 'Full-time'),
        ('part_time', 'Part-time'),
        ('contract', 'Contract'),
        ('temporary', 'Temporary'),
        ('internship', 'Internship'),
    ]

    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('closed', 'Closed'),
        ('expired', 'Expired'),
    ]

    EXPERIENCE_LEVEL_CHOICES = [
        ('entry', 'Entry Level'),
        ('mid', 'Mid Level'),
        ('senior', 'Senior Level'),
        ('lead', 'Lead/Principal'),
        ('executive', 'Executive'),
    ]

    recruiter = models.ForeignKey(
        Recruiter,
        on_delete=models.CASCADE,
        related_name='jobs'
    )

    # Basic Information
    title = models.CharField(max_length=200)
    description = models.TextField()
    requirements = models.TextField()
    responsibilities = models.TextField(blank=True, null=True)
    benefits = models.TextField(blank=True, null=True)

    # Job Details
    job_type = models.CharField(max_length=20, choices=JOB_TYPE_CHOICES)
    experience_level = models.CharField(
        max_length=20,
        choices=EXPERIENCE_LEVEL_CHOICES
    )
    industry = models.CharField(max_length=100, blank=True, null=True)
    category = models.CharField(max_length=100, blank=True, null=True)

    # Location
    location_type = models.CharField(
        max_length=20,
        choices=[
            ('on_site', 'On-site'),
            ('remote', 'Remote'),
            ('hybrid', 'Hybrid'),
        ],
        default='on_site'
    )
    country = models.CharField(max_length=100)
    city = models.CharField(max_length=100, blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)

    # Compensation
    salary_min = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )
    salary_max = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )
    salary_currency = models.CharField(max_length=3, default='USD')
    salary_period = models.CharField(
        max_length=20,
        choices=[
            ('hourly', 'Hourly'),
            ('monthly', 'Monthly'),
            ('yearly', 'Yearly'),
        ],
        default='yearly'
    )
    show_salary = models.BooleanField(default=True)

    # Requirements
    required_skills = models.JSONField(default=list, blank=True)
    preferred_skills = models.JSONField(default=list, blank=True)
    required_languages = models.JSONField(default=list, blank=True)
    education_level = models.CharField(max_length=100, blank=True, null=True)
    years_of_experience = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )

    # Relocation
    relocation_support = models.BooleanField(default=False)
    visa_sponsorship = models.BooleanField(default=False)
    relocation_package_details = models.TextField(blank=True, null=True)

    # Commission
    commission_type = models.CharField(
        max_length=20,
        choices=[
            ('fixed', 'Fixed Amount'),
            ('percentage', 'Percentage of Salary'),
            ('none', 'No Commission'),
        ],
        default='fixed'
    )
    commission_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )
    commission_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )

    # Status and Dates
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    published_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    application_deadline = models.DateTimeField(null=True, blank=True)

    # Source (if imported from social media)
    source = models.CharField(
        max_length=50,
        choices=[
            ('manual', 'Manual'),
            ('linkedin', 'LinkedIn'),
            ('indeed', 'Indeed'),
            ('twitter', 'Twitter/X'),
            ('other', 'Other'),
        ],
        default='manual'
    )
    source_url = models.URLField(blank=True, null=True)
    external_id = models.CharField(max_length=255, blank=True, null=True)

    # Analytics
    views_count = models.IntegerField(default=0)
    applications_count = models.IntegerField(default=0)
    shortlisted_count = models.IntegerField(default=0)
    hired_count = models.IntegerField(default=0)

    # AI Embeddings
    job_embedding = models.JSONField(null=True, blank=True)

    # SEO
    slug = models.SlugField(max_length=255, unique=True, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'jobs'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recruiter', 'status']),
            models.Index(fields=['country', 'status']),
            models.Index(fields=['status', '-published_at']),
            models.Index(fields=['slug']),
            models.Index(fields=['-created_at']),
        ]

    def clean(self):
        """Validate model fields"""
        super().clean()
        # Validate salary range
        validate_salary_range(self.salary_min, self.salary_max)

    def __str__(self):
        return f"{self.title} - {self.recruiter.company_name}"


class Application(models.Model):
    """
    Candidate applications to jobs
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('reviewed', 'Reviewed'),
        ('shortlisted', 'Shortlisted'),
        ('interview', 'Interview Scheduled'),
        ('offered', 'Offered'),
        ('hired', 'Hired'),
        ('rejected', 'Rejected'),
        ('withdrawn', 'Withdrawn'),
    ]

    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='applications'
    )
    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.CASCADE,
        related_name='applications'
    )

    # Application Details
    cover_letter = models.TextField(blank=True, null=True)
    cv_file = models.FileField(upload_to='applications/cvs/', blank=True, null=True)
    additional_documents = models.JSONField(default=list, blank=True)

    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    status_history = models.JSONField(default=list, blank=True)

    # Matching
    match_score = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    match_details = models.JSONField(default=dict, blank=True)

    # Notes from recruiter
    recruiter_notes = models.TextField(blank=True, null=True)

    # Timestamps
    applied_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    hired_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'applications'
        ordering = ['-applied_at']
        unique_together = ['job', 'candidate']
        indexes = [
            models.Index(fields=['job', 'status']),
            models.Index(fields=['candidate', 'status']),
            models.Index(fields=['-applied_at']),
        ]

    def __str__(self):
        return f"{self.candidate.user.full_name} -> {self.job.title}"


class SavedJob(models.Model):
    """
    Jobs saved/bookmarked by candidates
    """
    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.CASCADE,
        related_name='saved_jobs'
    )
    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='saved_by'
    )
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'saved_jobs'
        unique_together = ['candidate', 'job']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.candidate.user.full_name} saved {self.job.title}"


class JobView(models.Model):
    """
    Track job views for analytics
    """
    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='views'
    )
    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='job_views'
    )
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True, null=True)
    viewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'job_views'
        ordering = ['-viewed_at']
        indexes = [
            models.Index(fields=['job', '-viewed_at']),
        ]

    def __str__(self):
        return f"View of {self.job.title} at {self.viewed_at}"
