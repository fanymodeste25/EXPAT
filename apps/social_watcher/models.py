"""
Social media monitoring models
"""
from django.db import models
from apps.recruiters.models import Recruiter


class SocialSource(models.Model):
    """
    Social media sources to monitor for job postings
    """
    PLATFORM_CHOICES = [
        ('linkedin', 'LinkedIn'),
        ('twitter', 'Twitter/X'),
        ('indeed', 'Indeed'),
        ('facebook', 'Facebook'),
        ('custom', 'Custom RSS/API'),
    ]

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('error', 'Error'),
        ('inactive', 'Inactive'),
    ]

    recruiter = models.ForeignKey(
        Recruiter,
        on_delete=models.CASCADE,
        related_name='social_sources'
    )

    # Platform details
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES)
    account_url = models.URLField()
    account_id = models.CharField(max_length=255, blank=True, null=True)
    account_name = models.CharField(max_length=255, blank=True, null=True)

    # Keywords to monitor
    keywords = models.JSONField(
        default=list,
        blank=True,
        help_text="Keywords like 'expatrié', 'relocation', 'visa sponsorship', etc."
    )

    # Monitoring settings
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    check_frequency = models.IntegerField(
        default=60,
        help_text="Check frequency in minutes"
    )

    # Authentication (if needed)
    auth_token = models.TextField(blank=True, null=True)
    auth_token_expires = models.DateTimeField(null=True, blank=True)
    refresh_token = models.TextField(blank=True, null=True)

    # Stats
    last_checked_at = models.DateTimeField(null=True, blank=True)
    last_post_id = models.CharField(max_length=255, blank=True, null=True)
    total_posts_found = models.IntegerField(default=0)
    total_jobs_imported = models.IntegerField(default=0)

    # Error handling
    last_error = models.TextField(blank=True, null=True)
    error_count = models.IntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'social_sources'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recruiter', 'status']),
            models.Index(fields=['platform', 'status']),
            models.Index(fields=['status', 'last_checked_at']),
        ]

    def __str__(self):
        return f"{self.platform} - {self.account_name or self.account_url}"


class SocialPost(models.Model):
    """
    Posts detected from social media that might be job offers
    """
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('imported', 'Imported as Job'),
        ('ignored', 'Ignored'),
        ('irrelevant', 'Not a Job Posting'),
    ]

    source = models.ForeignKey(
        SocialSource,
        on_delete=models.CASCADE,
        related_name='posts'
    )

    # Post details
    platform = models.CharField(max_length=20)
    post_id = models.CharField(max_length=255)
    post_url = models.URLField()
    post_text = models.TextField()
    post_date = models.DateTimeField()

    # Media
    media_urls = models.JSONField(default=list, blank=True)

    # AI Analysis
    is_job_posting = models.BooleanField(null=True, blank=True)
    confidence_score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Confidence that this is a job posting (0-100)"
    )
    extracted_data = models.JSONField(
        default=dict,
        blank=True,
        help_text="Extracted job details (title, location, requirements, etc.)"
    )

    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    # Link to imported job
    imported_job = models.ForeignKey(
        'jobs.Job',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='source_post'
    )

    # Timestamps
    detected_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'social_posts'
        ordering = ['-post_date']
        unique_together = ['platform', 'post_id']
        indexes = [
            models.Index(fields=['source', 'status']),
            models.Index(fields=['status', '-post_date']),
            models.Index(fields=['platform', 'post_id']),
        ]

    def __str__(self):
        return f"{self.platform} post {self.post_id} - {self.status}"


class WatcherLog(models.Model):
    """
    Logs for social watcher activities
    """
    LOG_LEVEL_CHOICES = [
        ('info', 'Info'),
        ('warning', 'Warning'),
        ('error', 'Error'),
        ('success', 'Success'),
    ]

    source = models.ForeignKey(
        SocialSource,
        on_delete=models.CASCADE,
        related_name='logs',
        null=True,
        blank=True
    )

    level = models.CharField(max_length=20, choices=LOG_LEVEL_CHOICES)
    message = models.TextField()
    details = models.JSONField(default=dict, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'watcher_logs'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['source', '-timestamp']),
            models.Index(fields=['level', '-timestamp']),
        ]

    def __str__(self):
        return f"[{self.level.upper()}] {self.message[:50]}"
