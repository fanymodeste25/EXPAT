"""
Messaging system models
"""
from django.db import models
from apps.accounts.models import User


class Conversation(models.Model):
    """
    Conversation between candidates and recruiters
    """
    participants = models.ManyToManyField(
        User,
        related_name='conversations'
    )

    # Context
    application = models.ForeignKey(
        'jobs.Application',
        on_delete=models.CASCADE,
        related_name='conversations',
        null=True,
        blank=True
    )

    # Status
    is_archived = models.BooleanField(default=False)

    # Last message (denormalized for performance)
    last_message_at = models.DateTimeField(null=True, blank=True)
    last_message_preview = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'conversations'
        ordering = ['-last_message_at']
        indexes = [
            models.Index(fields=['-last_message_at']),
        ]

    def __str__(self):
        participants_names = ', '.join([u.full_name for u in self.participants.all()[:2]])
        return f"Conversation: {participants_names}"


class Message(models.Model):
    """
    Individual messages in conversations
    """
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_messages'
    )

    # Content
    content = models.TextField()
    attachments = models.JSONField(default=list, blank=True)

    # Status
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    is_deleted = models.BooleanField(default=False)

    # Timestamps
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'messages'
        ordering = ['sent_at']
        indexes = [
            models.Index(fields=['conversation', 'sent_at']),
            models.Index(fields=['sender', '-sent_at']),
        ]

    def __str__(self):
        return f"Message from {self.sender.full_name} at {self.sent_at}"


class Notification(models.Model):
    """
    User notifications
    """
    NOTIFICATION_TYPE_CHOICES = [
        ('new_job_match', 'New Job Match'),
        ('application_status', 'Application Status Update'),
        ('new_message', 'New Message'),
        ('interview_scheduled', 'Interview Scheduled'),
        ('payment_received', 'Payment Received'),
        ('subscription_expiring', 'Subscription Expiring'),
        ('profile_viewed', 'Profile Viewed'),
        ('other', 'Other'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    # Type and content
    notification_type = models.CharField(
        max_length=30,
        choices=NOTIFICATION_TYPE_CHOICES
    )
    title = models.CharField(max_length=200)
    message = models.TextField()

    # Related objects
    related_object_type = models.CharField(max_length=50, blank=True, null=True)
    related_object_id = models.IntegerField(blank=True, null=True)
    action_url = models.URLField(blank=True, null=True)

    # Status
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read', '-created_at']),
        ]

    def __str__(self):
        return f"{self.notification_type} for {self.user.full_name}"
