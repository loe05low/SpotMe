from django.contrib import admin
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'city', 'fitness_level', 'rating', 'nr_antrenamente', 'current_streak', 'created_at']
    list_filter = ['fitness_level', 'city', 'is_verified', 'is_premium', 'profile_visibility']
    search_fields = ['user__username', 'user__email', 'city', 'bio']
    readonly_fields = ['rating', 'nr_antrenamente', 'current_streak', 'longest_streak', 'total_workout_minutes', 'created_at', 'updated_at']
    fieldsets = (
        ('User', {
            'fields': ('user',)
        }),
        ('Personal Information', {
            'fields': ('avatar', 'bio', 'city', 'phone', 'date_of_birth', 'gender')
        }),
        ('Fitness', {
            'fields': ('fitness_level',)
        }),
        ('Statistics (Auto-calculated)', {
            'fields': ('rating', 'nr_antrenamente', 'current_streak', 'longest_streak', 'total_workout_minutes')
        }),
        ('Account Status', {
            'fields': ('is_verified', 'is_premium', 'email_verified')
        }),
        ('Privacy', {
            'fields': ('profile_visibility', 'show_phone')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
