from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.text import slugify
import os


def gym_image_path(instance, filename):
    """Generate upload path for gym images"""
    ext = filename.split('.')[-1]
    filename = f"{instance.slug}_main.{ext}"
    return os.path.join('gyms', filename)


class Gym(models.Model):
    """Model for gym/fitness center locations"""

    STATUS_CHOICES = [
        ('ACTIVE', 'Activ'),
        ('CLOSED_TEMP', 'Închis Temporar'),
        ('CLOSED_PERM', 'Închis Permanent'),
        ('PENDING', 'Pending Approval'),
    ]

    # Basic Information
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    address = models.CharField(max_length=300)
    city = models.CharField(max_length=100, db_index=True)
    postal_code = models.CharField(max_length=20, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)

    # Details
    description = models.TextField(blank=True)
    facilities = models.TextField(blank=True, help_text="Comma-separated list of facilities")
    schedule = models.JSONField(default=dict, blank=True, help_text="Opening hours in JSON format")

    # Location
    latitude = models.DecimalField(max_digits=9, decimal_places=6, db_index=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, db_index=True)

    # Media
    main_image = models.ImageField(upload_to=gym_image_path, null=True, blank=True)
    gallery_images = models.JSONField(default=list, blank=True, help_text="Array of image URLs")

    # Pricing
    monthly_price = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )
    has_free_trial = models.BooleanField(default=False)

    # Rating & Stats
    average_rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        db_index=True
    )
    review_count = models.PositiveIntegerField(default=0)
    sessions_count = models.PositiveIntegerField(default=0)

    # Status
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='PENDING', db_index=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    verified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-average_rating', 'name']
        indexes = [
            models.Index(fields=['city', 'status']),
            models.Index(fields=['latitude', 'longitude']),
        ]

    def __str__(self):
        return f"{self.name} - {self.city}"

    def save(self, *args, **kwargs):
        """Auto-generate slug from name if not provided"""
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class GymReview(models.Model):
    """Reviews for gyms"""

    # Relationships
    user = models.ForeignKey('accounts.UserProfile', on_delete=models.CASCADE, related_name='gym_reviews')
    gym = models.ForeignKey(Gym, on_delete=models.CASCADE, related_name='reviews')

    # Rating
    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    review_text = models.TextField()

    # Detailed Ratings
    cleanliness_rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True
    )
    equipment_rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True
    )
    staff_rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True
    )
    value_rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True,
        help_text="Value for money"
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ['user', 'gym']  # One review per user per gym

    def __str__(self):
        return f"{self.user.user.username} - {self.gym.name} ({self.rating}★)"
