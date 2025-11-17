"""
Views for messaging app
"""
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Conversation, Message, Notification
from .serializers import (
    ConversationSerializer, ConversationListSerializer, MessageSerializer,
    MessageCreateSerializer, NotificationSerializer, NotificationMarkReadSerializer
)


class ConversationViewSet(viewsets.ModelViewSet):
    """ViewSet for Conversation model"""
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['is_archived']

    def get_queryset(self):
        return Conversation.objects.filter(participants=self.request.user)

    def get_serializer_class(self):
        if self.action == 'list':
            return ConversationListSerializer
        return ConversationSerializer

    @action(detail=True, methods=['post'])
    def archive(self, request, pk=None):
        """Archive a conversation"""
        conversation = self.get_object()
        conversation.is_archived = True
        conversation.save()
        return Response({'status': 'Conversation archived'})

    @action(detail=True, methods=['post'])
    def unarchive(self, request, pk=None):
        """Unarchive a conversation"""
        conversation = self.get_object()
        conversation.is_archived = False
        conversation.save()
        return Response({'status': 'Conversation unarchived'})


class MessageViewSet(viewsets.ModelViewSet):
    """ViewSet for Message model"""
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['conversation', 'is_read']

    def get_queryset(self):
        return Message.objects.filter(
            conversation__participants=self.request.user
        )

    def get_serializer_class(self):
        if self.action == 'create':
            return MessageCreateSerializer
        return MessageSerializer

    def perform_create(self, serializer):
        from django.utils import timezone
        message = serializer.save(sender=self.request.user)

        # Update conversation
        conversation = message.conversation
        conversation.last_message_at = timezone.now()
        conversation.last_message_preview = message.content[:100]
        conversation.save()

    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """Mark message as read"""
        from django.utils import timezone
        message = self.get_object()
        message.is_read = True
        message.read_at = timezone.now()
        message.save()
        return Response({'status': 'Message marked as read'})


class NotificationViewSet(viewsets.ModelViewSet):
    """ViewSet for Notification model"""
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['notification_type', 'is_read']

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

    serializer_class = NotificationSerializer

    @action(detail=False, methods=['post'])
    def mark_read(self, request):
        """Mark notifications as read"""
        serializer = NotificationMarkReadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        from django.utils import timezone

        if serializer.validated_data.get('mark_all'):
            # Mark all as read
            Notification.objects.filter(
                user=request.user,
                is_read=False
            ).update(is_read=True, read_at=timezone.now())
            count = Notification.objects.filter(user=request.user, is_read=True).count()
        else:
            # Mark specific notifications as read
            notification_ids = serializer.validated_data.get('notification_ids', [])
            Notification.objects.filter(
                id__in=notification_ids,
                user=request.user
            ).update(is_read=True, read_at=timezone.now())
            count = len(notification_ids)

        return Response({'status': f'{count} notifications marked as read'})

    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        """Get count of unread notifications"""
        count = Notification.objects.filter(
            user=request.user,
            is_read=False
        ).count()
        return Response({'unread_count': count})
