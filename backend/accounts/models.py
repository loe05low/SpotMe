from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from PIL import Image
import os


def user_avatar_path(instance, filename):
    """Generate upload path for user avatars"""
    ext = filename.split('.')[-1]
    filename = f"{instance.user.username}_avatar.{ext}"
    return os.path.join('avatars', filename)


class UserProfile(models.Model):
    """Extended user profile with fitness-related information and statistics"""

    GENDER_CHOICES = [
        ('M', 'Masculin'),
        ('F', 'Feminin'),
        ('O', 'Altul'),
    ]

    FITNESS_LEVEL_CHOICES = [
        ('BEGINNER', 'Începător'),
        ('INTERMEDIATE', 'Intermediar'),
        ('ADVANCED', 'Avansat'),
        ('EXPERT', 'Expert'),
    ]

    VISIBILITY_CHOICES = [
        ('PUBLIC', 'Public'),
        ('FRIENDS', 'Prieteni'),
        ('PRIVATE', 'Privat'),
    ]

    # OneToOne relationship with Django User
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')

    # Personal Information
    avatar = models.ImageField(upload_to=user_avatar_path, null=True, blank=True)
    bio = models.CharField(max_length=140, blank=True, default='')
    city = models.CharField(max_length=100, db_index=True)
    phone = models.CharField(max_length=20, blank=True, default='')
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, default='O')

    # Fitness Level
    fitness_level = models.CharField(
        max_length=15,
        choices=FITNESS_LEVEL_CHOICES,
        default='BEGINNER',
        db_index=True
    )

    # Auto-calculated Statistics
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        db_index=True
    )
    nr_antrenamente = models.PositiveIntegerField(default=0, db_index=True)
    current_streak = models.PositiveIntegerField(default=0, db_index=True)
    longest_streak = models.PositiveIntegerField(default=0)
    last_workout_date = models.DateField(null=True, blank=True)
    total_workout_minutes = models.PositiveIntegerField(default=0)

    # Account Status
    is_verified = models.BooleanField(default=False)
    is_premium = models.BooleanField(default=False)
    email_verified = models.BooleanField(default=False)

    # Privacy Settings
    profile_visibility = models.CharField(
        max_length=10,
        choices=VISIBILITY_CHOICES,
        default='PUBLIC'
    )
    show_phone = models.BooleanField(default=False)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_active = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['city', 'rating']),
            models.Index(fields=['nr_antrenamente']),
            models.Index(fields=['current_streak']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.city}"

    def save(self, *args, **kwargs):
        """Override save to resize avatar image"""
        super().save(*args, **kwargs)

        if self.avatar:
            try:
                img = Image.open(self.avatar.path)

                # Resize if image is too large
                if img.height > 300 or img.width > 300:
                    output_size = (300, 300)
                    img.thumbnail(output_size)
                    img.save(self.avatar.path)
            except Exception:
                pass  # If image processing fails, continue without resizing

    @property
    def full_name(self):
        """Get user's full name"""
        return f"{self.user.first_name} {self.user.last_name}".strip() or self.user.username

    @property
    def age(self):
        """Calculate age from date of birth"""
        if not self.date_of_birth:
            return None
        from datetime import date
        today = date.today()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )
