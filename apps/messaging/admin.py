from django.contrib import admin
from .models import Conversation, Message, Notification


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['id', 'application', 'is_archived', 'last_message_at', 'created_at']
    list_filter = ['is_archived', 'last_message_at', 'created_at']
    search_fields = ['participants__email', 'application__job__title']
    readonly_fields = ['last_message_at', 'last_message_preview']
    ordering = ['-last_message_at']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['sender', 'conversation', 'is_read', 'sent_at']
    list_filter = ['is_read', 'is_deleted', 'sent_at']
    search_fields = ['sender__email', 'content']
    readonly_fields = ['sent_at']
    ordering = ['-sent_at']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'notification_type', 'title', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read', 'created_at']
    search_fields = ['user__email', 'title', 'message']
    readonly_fields = ['created_at']
    ordering = ['-created_at']
