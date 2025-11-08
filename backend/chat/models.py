from django.db import models
import os


def message_image_path(instance, filename):
    """Generate upload path for message images"""
    ext = filename.split('.')[-1]
    filename = f"msg_{instance.id}_{instance.created_at.timestamp()}.{ext}"
    return os.path.join('messages', filename)


class Conversation(models.Model):
    """Chat conversations (private or group)"""

    CONVERSATION_TYPE_CHOICES = [
        ('PRIVATE', 'Privat'),
        ('GROUP', 'Grup'),
    ]

    # Type
    conversation_type = models.CharField(max_length=10, choices=CONVERSATION_TYPE_CHOICES)

    # For private conversations
    user1 = models.ForeignKey(
        'accounts.UserProfile',
        on_delete=models.CASCADE,
        related_name='conversations_as_user1',
        null=True,
        blank=True
    )
    user2 = models.ForeignKey(
        'accounts.UserProfile',
        on_delete=models.CASCADE,
        related_name='conversations_as_user2',
        null=True,
        blank=True
    )

    # For group conversations
    session = models.OneToOneField(
        'workouts.Session',
        on_delete=models.CASCADE,
        related_name='conversation',
        null=True,
        blank=True
    )
    group_name = models.CharField(max_length=200, blank=True)
    group_image = models.ImageField(upload_to='group_images/', null=True, blank=True)

    # Tracking
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_message_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-last_message_at']
        indexes = [
            models.Index(fields=['conversation_type', 'last_message_at']),
            models.Index(fields=['user1', 'user2']),
        ]

    def __str__(self):
        if self.conversation_type == 'PRIVATE':
            return f"Chat: {self.user1.user.username} ↔ {self.user2.user.username}"
        return f"Group: {self.group_name}"


class Message(models.Model):
    """Messages in conversations"""

    MESSAGE_TYPE_CHOICES = [
        ('TEXT', 'Text'),
        ('IMAGE', 'Imagine'),
        ('SYSTEM', 'System'),
    ]

    # Relationships
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    sender = models.ForeignKey(
        'accounts.UserProfile',
        on_delete=models.CASCADE,
        related_name='sent_messages',
        null=True,
        blank=True  # Null for system messages
    )

    # Content
    message_type = models.CharField(max_length=10, choices=MESSAGE_TYPE_CHOICES, default='TEXT')
    text = models.TextField(max_length=1000, blank=True)
    image = models.ImageField(upload_to=message_image_path, null=True, blank=True)

    # Read Tracking
    is_read = models.BooleanField(default=False, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)

    # Edit/Delete
    is_edited = models.BooleanField(default=False)
    is_deleted = models.BooleanField(default=False)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['conversation', 'created_at']),
            models.Index(fields=['sender']),
            models.Index(fields=['is_read']),
        ]

    def __str__(self):
        sender_name = self.sender.user.username if self.sender else 'System'
        return f"{sender_name}: {self.text[:50]}"


class MessageReadReceipt(models.Model):
    """Track read status in group chats"""

    # Relationships
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        related_name='read_receipts'
    )
    user = models.ForeignKey(
        'accounts.UserProfile',
        on_delete=models.CASCADE,
        related_name='message_read_receipts'
    )

    # Timestamp
    read_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['message', 'user']
        ordering = ['read_at']

    def __str__(self):
        return f"{self.user.user.username} read msg {self.message.id}"
