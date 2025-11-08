from django.db import models


class BlockedUser(models.Model):
    """Track blocked users"""

    # Relationships
    blocker = models.ForeignKey(
        'accounts.UserProfile',
        on_delete=models.CASCADE,
        related_name='blocked_users'
    )
    blocked = models.ForeignKey(
        'accounts.UserProfile',
        on_delete=models.CASCADE,
        related_name='blocked_by'
    )

    # Details
    reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['blocker', 'blocked']
        indexes = [
            models.Index(fields=['blocker', 'blocked']),
        ]

    def __str__(self):
        return f"{self.blocker.user.username} blocked {self.blocked.user.username}"


class Friendship(models.Model):
    """Friend relationships between users"""

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('ACCEPTED', 'Acceptat'),
        ('REJECTED', 'Respins'),
    ]

    # Relationships (user1 is the one who sent the request)
    user1 = models.ForeignKey(
        'accounts.UserProfile',
        on_delete=models.CASCADE,
        related_name='friendships_initiated'
    )
    user2 = models.ForeignKey(
        'accounts.UserProfile',
        on_delete=models.CASCADE,
        related_name='friendships_received'
    )

    # Status
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='PENDING', db_index=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    accepted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ['user1', 'user2']
        indexes = [
            models.Index(fields=['user1', 'status']),
            models.Index(fields=['user2', 'status']),
        ]

    def __str__(self):
        return f"{self.user1.user.username} → {self.user2.user.username} ({self.status})"


class Notification(models.Model):
    """User notifications"""

    NOTIFICATION_TYPE_CHOICES = [
        ('SESSION_INVITE', 'Invitație Sesiune'),
        ('SESSION_REMINDER', 'Reminder Sesiune'),
        ('NEW_MESSAGE', 'Mesaj Nou'),
        ('RATING_RECEIVED', 'Rating Primit'),
        ('ACHIEVEMENT_UNLOCKED', 'Achievement Deblocat'),
        ('GOAL_COMPLETED', 'Obiectiv Completat'),
        ('FRIEND_REQUEST', 'Cerere Prietenie'),
        ('SESSION_CANCELLED', 'Sesiune Anulată'),
        ('SESSION_UPDATED', 'Sesiune Actualizată'),
    ]

    # Recipient
    user = models.ForeignKey(
        'accounts.UserProfile',
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    # Notification Content
    notification_type = models.CharField(max_length=25, choices=NOTIFICATION_TYPE_CHOICES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    link_url = models.CharField(max_length=300, blank=True)

    # Related Objects (optional)
    related_session = models.ForeignKey(
        'workouts.Session',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notifications'
    )
    related_user = models.ForeignKey(
        'accounts.UserProfile',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='related_notifications'
    )

    # Read Status
    is_read = models.BooleanField(default=False, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)

    # Timestamp
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read', 'created_at']),
        ]

    def __str__(self):
        return f"{self.user.user.username}: {self.title}"
