"""
Recruiter and company models
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.accounts.models import User


class Recruiter(models.Model):
    """
    Extended profile for recruiters/companies
    """
    COMPANY_SIZE_CHOICES = [
        ('1-10', '1-10 employees'),
        ('11-50', '11-50 employees'),
        ('51-200', '51-200 employees'),
        ('201-500', '201-500 employees'),
        ('501-1000', '501-1000 employees'),
        ('1001+', '1001+ employees'),
    ]

    SUBSCRIPTION_PLAN_CHOICES = [
        ('free', 'Free Trial'),
        ('basic', 'Basic'),
        ('professional', 'Professional'),
        ('enterprise', 'Enterprise'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='recruiter_profile'
    )

    # Company Information
    company_name = models.CharField(max_length=200)
    company_website = models.URLField(blank=True, null=True)
    company_logo = models.ImageField(upload_to='company_logos/', blank=True, null=True)
    company_description = models.TextField(blank=True, null=True)
    company_size = models.CharField(
        max_length=20,
        choices=COMPANY_SIZE_CHOICES,
        blank=True,
        null=True
    )
    industry = models.CharField(max_length=100, blank=True, null=True)

    # Location
    headquarters_country = models.CharField(max_length=100)
    headquarters_city = models.CharField(max_length=100, blank=True, null=True)
    operating_countries = models.JSONField(default=list, blank=True)

    # Contact
    contact_person = models.CharField(max_length=200)
    contact_position = models.CharField(max_length=200, blank=True, null=True)
    contact_phone = models.CharField(max_length=20, blank=True, null=True)

    # Verification
    is_verified = models.BooleanField(default=False)
    verification_documents = models.JSONField(default=list, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)

    # Subscription
    subscription_plan = models.CharField(
        max_length=20,
        choices=SUBSCRIPTION_PLAN_CHOICES,
        default='free'
    )
    subscription_start_date = models.DateTimeField(null=True, blank=True)
    subscription_end_date = models.DateTimeField(null=True, blank=True)
    stripe_customer_id = models.CharField(max_length=255, blank=True, null=True)
    stripe_subscription_id = models.CharField(max_length=255, blank=True, null=True)

    # Limits based on subscription
    monthly_job_posts_limit = models.IntegerField(default=5)
    monthly_job_posts_used = models.IntegerField(default=0)
    monthly_candidate_contacts_limit = models.IntegerField(default=20)
    monthly_candidate_contacts_used = models.IntegerField(default=0)

    # Stats
    total_jobs_posted = models.IntegerField(default=0)
    total_hires = models.IntegerField(default=0)
    total_commission_paid = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    # Social Media Links
    linkedin_company_url = models.URLField(blank=True, null=True)
    twitter_url = models.URLField(blank=True, null=True)
    facebook_url = models.URLField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'recruiters'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['company_name']),
            models.Index(fields=['is_verified']),
            models.Index(fields=['subscription_plan']),
        ]

    def __str__(self):
        return f"{self.company_name} - {self.user.email}"

    def reset_monthly_limits(self):
        """Reset monthly usage counters"""
        self.monthly_job_posts_used = 0
        self.monthly_candidate_contacts_used = 0
        self.save(update_fields=['monthly_job_posts_used', 'monthly_candidate_contacts_used'])

    def can_post_job(self):
        """Check if recruiter can post another job"""
        return self.monthly_job_posts_used < self.monthly_job_posts_limit

    def can_contact_candidate(self):
        """Check if recruiter can contact another candidate"""
        return self.monthly_candidate_contacts_used < self.monthly_candidate_contacts_limit


class RecruiterReview(models.Model):
    """
    Reviews from candidates about recruiters/companies
    """
    recruiter = models.ForeignKey(
        Recruiter,
        on_delete=models.CASCADE,
        related_name='reviews'
    )
    candidate = models.ForeignKey(
        'candidates.Candidate',
        on_delete=models.CASCADE,
        related_name='recruiter_reviews'
    )
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    title = models.CharField(max_length=200, blank=True, null=True)
    comment = models.TextField(blank=True, null=True)
    is_verified_hire = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'recruiter_reviews'
        ordering = ['-created_at']
        unique_together = ['recruiter', 'candidate']

    def __str__(self):
        return f"Review for {self.recruiter.company_name} by {self.candidate.user.full_name}"
