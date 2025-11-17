"""
Serializers for messaging app
"""
from rest_framework import serializers
from .models import Conversation, Message, Notification
from apps.accounts.serializers import UserSerializer


class MessageSerializer(serializers.ModelSerializer):
    """Serializer for Message"""
    sender = UserSerializer(read_only=True)

    class Meta:
        model = Message
        fields = ['id', 'conversation', 'sender', 'content', 'attachments', 'is_read',
                 'read_at', 'is_deleted', 'sent_at']
        read_only_fields = ['id', 'sender', 'is_read', 'read_at', 'sent_at']


class MessageCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating Message"""

    class Meta:
        model = Message
        fields = ['conversation', 'content', 'attachments']


class ConversationSerializer(serializers.ModelSerializer):
    """Serializer for Conversation with messages"""
    participants = UserSerializer(many=True, read_only=True)
    messages = MessageSerializer(many=True, read_only=True)
    last_message = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = ['id', 'participants', 'application', 'is_archived', 'last_message_at',
                 'last_message_preview', 'messages', 'last_message', 'created_at', 'updated_at']
        read_only_fields = ['id', 'last_message_at', 'last_message_preview', 'created_at', 'updated_at']

    def get_last_message(self, obj):
        last_msg = obj.messages.order_by('-sent_at').first()
        if last_msg:
            return MessageSerializer(last_msg).data
        return None


class ConversationListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for conversation lists"""
    participant_names = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = ['id', 'participant_names', 'application', 'is_archived',
                 'last_message_at', 'last_message_preview', 'created_at']
        read_only_fields = ['id']

    def get_participant_names(self, obj):
        return [user.full_name for user in obj.participants.all()]


class NotificationSerializer(serializers.ModelSerializer):
    """Serializer for Notification"""

    class Meta:
        model = Notification
        fields = ['id', 'user', 'notification_type', 'title', 'message',
                 'related_object_type', 'related_object_id', 'action_url',
                 'is_read', 'read_at', 'created_at']
        read_only_fields = ['id', 'created_at']


class NotificationMarkReadSerializer(serializers.Serializer):
    """Serializer for marking notifications as read"""
    notification_ids = serializers.ListField(
        child=serializers.IntegerField(),
        required=False
    )
    mark_all = serializers.BooleanField(default=False)
