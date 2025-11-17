"""
AI-powered matching models
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.candidates.models import Candidate
from apps.jobs.models import Job


class JobMatch(models.Model):
    """
    AI-generated matches between candidates and jobs
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('viewed', 'Viewed by Candidate'),
        ('interested', 'Candidate Interested'),
        ('not_interested', 'Not Interested'),
        ('applied', 'Applied'),
    ]

    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.CASCADE,
        related_name='job_matches'
    )
    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='candidate_matches'
    )

    # Matching Score (0-100)
    overall_score = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )

    # Detailed scores
    skills_score = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    experience_score = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    location_score = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    salary_score = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    education_score = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        null=True,
        blank=True
    )

    # Match details (JSON with explanation)
    match_explanation = models.JSONField(default=dict, blank=True)
    missing_skills = models.JSONField(default=list, blank=True)
    matching_skills = models.JSONField(default=list, blank=True)

    # Status
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    # Notifications
    notification_sent = models.BooleanField(default=False)
    notification_sent_at = models.DateTimeField(null=True, blank=True)

    # Timestamps
    matched_at = models.DateTimeField(auto_now_add=True)
    viewed_at = models.DateTimeField(null=True, blank=True)
    responded_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'job_matches'
        ordering = ['-overall_score', '-matched_at']
        unique_together = ['candidate', 'job']
        indexes = [
            models.Index(fields=['candidate', '-overall_score']),
            models.Index(fields=['job', '-overall_score']),
            models.Index(fields=['status', '-matched_at']),
        ]

    def __str__(self):
        return f"{self.candidate.user.full_name} <-> {self.job.title} ({self.overall_score}%)"


class MatchingWeight(models.Model):
    """
    Configurable weights for matching algorithm
    """
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    # Weights (0-1, must sum to 1.0)
    skills_weight = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.35,
        validators=[MinValueValidator(0), MaxValueValidator(1)]
    )
    experience_weight = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.25,
        validators=[MinValueValidator(0), MaxValueValidator(1)]
    )
    location_weight = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.15,
        validators=[MinValueValidator(0), MaxValueValidator(1)]
    )
    salary_weight = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.15,
        validators=[MinValueValidator(0), MaxValueValidator(1)]
    )
    education_weight = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.10,
        validators=[MinValueValidator(0), MaxValueValidator(1)]
    )

    is_active = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'matching_weights'
        ordering = ['-is_active', '-created_at']

    def __str__(self):
        return f"{self.name} ({'Active' if self.is_active else 'Inactive'})"

    def save(self, *args, **kwargs):
        # Ensure only one active configuration
        if self.is_active:
            MatchingWeight.objects.filter(is_active=True).update(is_active=False)
        super().save(*args, **kwargs)
