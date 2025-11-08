from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
import os


def session_image_path(instance, filename):
    """Generate upload path for session images"""
    ext = filename.split('.')[-1]
    filename = f"session_{instance.id}_{timezone.now().timestamp()}.{ext}"
    return os.path.join('sessions', filename)


class Session(models.Model):
    """Model for workout sessions"""

    WORKOUT_TYPE_CHOICES = [
        ('CARDIO', 'Cardio'),
        ('STRENGTH', 'Forță'),
        ('CROSSFIT', 'CrossFit'),
        ('YOGA', 'Yoga'),
        ('PILATES', 'Pilates'),
        ('BOXING', 'Box'),
        ('MARTIAL_ARTS', 'Arte Marțiale'),
        ('SWIMMING', 'Înot'),
        ('CYCLING', 'Cycling'),
        ('HIIT', 'HIIT'),
        ('FUNCTIONAL', 'Functional'),
        ('BODYBUILDING', 'Bodybuilding'),
        ('CALISTHENICS', 'Calisthenics'),
        ('OTHER', 'Altul'),
    ]

    STATUS_CHOICES = [
        ('SCHEDULED', 'Programat'),
        ('ACTIVE', 'Activ'),
        ('COMPLETED', 'Finalizat'),
        ('CANCELLED', 'Anulat'),
    ]

    # Organizer
    organizer = models.ForeignKey(
        'accounts.UserProfile',
        on_delete=models.CASCADE,
        related_name='organized_sessions'
    )

    # Session Details
    workout_type = models.CharField(max_length=20, choices=WORKOUT_TYPE_CHOICES, db_index=True)
    gym = models.ForeignKey('gyms.Gym', on_delete=models.CASCADE, related_name='sessions')
    city = models.CharField(max_length=100, db_index=True)  # Denormalized for fast filtering

    # Schedule
    session_date = models.DateField(db_index=True)
    session_time = models.TimeField()
    duration_minutes = models.PositiveIntegerField(
        default=60,
        validators=[MinValueValidator(15), MaxValueValidator(300)]
    )

    # Content
    title = models.CharField(max_length=200)
    description = models.TextField()
    image = models.ImageField(upload_to=session_image_path, null=True, blank=True)

    # Privacy & Limits
    is_private = models.BooleanField(default=False)
    max_participants = models.PositiveIntegerField(
        default=5,
        validators=[MinValueValidator(2), MaxValueValidator(50)]
    )
    min_fitness_level = models.CharField(
        max_length=15,
        choices=[
            ('BEGINNER', 'Începător'),
            ('INTERMEDIATE', 'Intermediar'),
            ('ADVANCED', 'Avansat'),
            ('EXPERT', 'Expert'),
        ],
        default='BEGINNER'
    )

    # Status
    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default='SCHEDULED',
        db_index=True
    )

    # Completion
    completed_at = models.DateTimeField(null=True, blank=True)
    organizer_completed = models.BooleanField(default=False)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['session_date', 'session_time']
        indexes = [
            models.Index(fields=['session_date', 'session_time']),
            models.Index(fields=['city', 'workout_type', 'status']),
            models.Index(fields=['organizer', 'status']),
        ]

    def __str__(self):
        return f"{self.title} - {self.session_date} {self.session_time}"

    @property
    def is_full(self):
        """Check if session is at capacity"""
        participant_count = self.participants.filter(has_completed=False).count()
        return participant_count >= self.max_participants

    @property
    def available_spots(self):
        """Get number of available spots"""
        participant_count = self.participants.filter(has_completed=False).count()
        return max(0, self.max_participants - participant_count)

    @property
    def participant_count(self):
        """Get current participant count"""
        return self.participants.filter(has_completed=False).count()


class SessionParticipant(models.Model):
    """Track participants in workout sessions"""

    # Relationships
    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name='participants')
    participant = models.ForeignKey(
        'accounts.UserProfile',
        on_delete=models.CASCADE,
        related_name='joined_sessions'
    )

    # Participation Details
    joined_at = models.DateTimeField(auto_now_add=True)
    has_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)

    # Rating Flags
    has_rated_organizer = models.BooleanField(default=False)
    has_rated_session = models.BooleanField(default=False)

    class Meta:
        unique_together = ['session', 'participant']
        ordering = ['joined_at']

    def __str__(self):
        return f"{self.participant.user.username} @ {self.session.title}"


class Rating(models.Model):
    """Ratings between users after sessions"""

    # Relationships
    rater = models.ForeignKey(
        'accounts.UserProfile',
        on_delete=models.CASCADE,
        related_name='ratings_given'
    )
    rated_user = models.ForeignKey(
        'accounts.UserProfile',
        on_delete=models.CASCADE,
        related_name='ratings_received'
    )
    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name='ratings')

    # Rating
    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    feedback = models.TextField(max_length=500, blank=True)

    # Detailed Ratings (Optional)
    punctuality = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True
    )
    motivation = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True
    )
    friendliness = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['rater', 'rated_user', 'session']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.rater.user.username} → {self.rated_user.user.username} ({self.rating}★)"
