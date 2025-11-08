from django.db import models
from django.core.validators import MinValueValidator


class Goal(models.Model):
    """Template for user goals"""

    GOAL_TYPE_CHOICES = [
        ('WORKOUT_COUNT', 'Număr Antrenamente'),
        ('STREAK_DAYS', 'Streak Zile'),
        ('DURATION_MINUTES', 'Durată Totală în minute'),
        ('SPECIFIC_TYPE', 'Tip Specific Antrenament'),
    ]

    DIFFICULTY_CHOICES = [
        ('EASY', 'Ușor'),
        ('MEDIUM', 'Mediu'),
        ('HARD', 'Dificil'),
    ]

    # Goal Details
    name = models.CharField(max_length=200)
    description = models.TextField()
    goal_type = models.CharField(max_length=20, choices=GOAL_TYPE_CHOICES)
    target_value = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    # For specific workout type goals
    specific_workout_type = models.CharField(max_length=20, blank=True, null=True)

    # Reward
    badge_icon = models.CharField(max_length=50, default='trophy')
    reward_points = models.PositiveIntegerField(default=10)

    # Metadata
    is_active = models.BooleanField(default=True)
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='MEDIUM')

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['difficulty', 'target_value']

    def __str__(self):
        return f"{self.name} ({self.target_value})"


class UserGoal(models.Model):
    """User's progress on goals"""

    STATUS_CHOICES = [
        ('ACTIVE', 'Activ'),
        ('COMPLETED', 'Completat'),
        ('ABANDONED', 'Abandonat'),
    ]

    # Relationships
    user = models.ForeignKey('accounts.UserProfile', on_delete=models.CASCADE, related_name='goals')
    goal = models.ForeignKey(Goal, on_delete=models.CASCADE, related_name='user_goals')

    # Progress
    current_value = models.PositiveIntegerField(default=0)
    target_value = models.PositiveIntegerField()  # Copied from Goal for historical accuracy

    # Status
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='ACTIVE')

    # Timeline
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    deadline = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['-started_at']

    def __str__(self):
        return f"{self.user.user.username} - {self.goal.name} ({self.current_value}/{self.target_value})"

    @property
    def progress_percentage(self):
        """Calculate progress percentage"""
        if self.target_value == 0:
            return 0
        return min(100, int((self.current_value / self.target_value) * 100))


class Achievement(models.Model):
    """Template for achievements"""

    ACHIEVEMENT_TYPE_CHOICES = [
        ('TOTAL_WORKOUTS', 'Total Antrenamente'),
        ('STREAK_RECORD', 'Streak Record'),
        ('RATING_AVERAGE', 'Rating Mediu'),
        ('SESSIONS_ORGANIZED', 'Sesiuni Organizate'),
        ('SPECIAL', 'Special'),
    ]

    RARITY_CHOICES = [
        ('COMMON', 'Comun'),
        ('RARE', 'Rar'),
        ('EPIC', 'Epic'),
        ('LEGENDARY', 'Legendar'),
    ]

    # Achievement Details
    name = models.CharField(max_length=200)
    description = models.TextField()
    achievement_type = models.CharField(max_length=20, choices=ACHIEVEMENT_TYPE_CHOICES)
    required_value = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    # Visual
    badge_icon = models.CharField(max_length=50, default='star')
    badge_color = models.CharField(max_length=20, default='gold')

    # Metadata
    rarity = models.CharField(max_length=15, choices=RARITY_CHOICES, default='COMMON')
    points = models.PositiveIntegerField(default=10)
    is_active = models.BooleanField(default=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['required_value']

    def __str__(self):
        return f"{self.name} ({self.rarity})"


class UserAchievement(models.Model):
    """User's unlocked achievements"""

    # Relationships
    user = models.ForeignKey(
        'accounts.UserProfile',
        on_delete=models.CASCADE,
        related_name='achievements'
    )
    achievement = models.ForeignKey(
        Achievement,
        on_delete=models.CASCADE,
        related_name='user_achievements'
    )

    # Details
    unlocked_at = models.DateTimeField(auto_now_add=True)
    is_showcased = models.BooleanField(default=False)  # Display on profile

    class Meta:
        unique_together = ['user', 'achievement']
        ordering = ['-unlocked_at']

    def __str__(self):
        return f"{self.user.user.username} - {self.achievement.name}"
