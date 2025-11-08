from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.utils import timezone
from datetime import date, timedelta
from decimal import Decimal

from .models import Session, SessionParticipant, Rating
from chat.models import Conversation, Message
from social.models import Notification
from goals.models import UserGoal, UserAchievement, Achievement


@receiver(post_save, sender=Session)
def create_group_chat_for_session(sender, instance, created, **kwargs):
    """
    Automatically create a group conversation when a new session is created
    """
    if created:
        Conversation.objects.create(
            conversation_type='GROUP',
            session=instance,
            group_name=f"Chat: {instance.title}"
        )


@receiver(post_save, sender=SessionParticipant)
def handle_session_completion(sender, instance, created, **kwargs):
    """
    When a participant completes a session, trigger automatic progress tracking
    This is the core business logic for streak calculation, goals, and achievements
    """
    if not created and instance.has_completed and instance.completed_at:
        participant = instance.participant
        session = instance.session
        today = date.today()

        # Update profile statistics
        participant.nr_antrenamente += 1
        participant.total_workout_minutes += session.duration_minutes

        # Streak Calculation Logic
        if participant.last_workout_date:
            days_diff = (today - participant.last_workout_date).days

            if days_diff == 1:
                # Consecutive day - increment streak
                participant.current_streak += 1
            elif days_diff == 0:
                # Same day workout - no streak change
                pass
            else:
                # Streak broken - reset to 1
                participant.current_streak = 1
        else:
            # First workout ever
            participant.current_streak = 1

        # Update longest streak if current is higher
        if participant.current_streak > participant.longest_streak:
            participant.longest_streak = participant.current_streak

        # Update last workout date
        participant.last_workout_date = today

        # Save profile
        participant.save()

        # Update Workout Count Goals
        workout_goals = UserGoal.objects.filter(
            user=participant,
            status='ACTIVE',
            goal__goal_type='WORKOUT_COUNT'
        )
        for goal in workout_goals:
            goal.current_value = participant.nr_antrenamente
            if goal.current_value >= goal.target_value:
                goal.status = 'COMPLETED'
                goal.completed_at = timezone.now()

                # Create notification
                Notification.objects.create(
                    user=participant,
                    notification_type='GOAL_COMPLETED',
                    title='Obiectiv Completat!',
                    message=f'Ai completat obiectivul: {goal.goal.name}'
                )
            goal.save()

        # Update Streak Goals
        streak_goals = UserGoal.objects.filter(
            user=participant,
            status='ACTIVE',
            goal__goal_type='STREAK_DAYS'
        )
        for goal in streak_goals:
            goal.current_value = participant.current_streak
            if goal.current_value >= goal.target_value:
                goal.status = 'COMPLETED'
                goal.completed_at = timezone.now()

                Notification.objects.create(
                    user=participant,
                    notification_type='GOAL_COMPLETED',
                    title='Obiectiv Completat!',
                    message=f'Ai completat obiectivul: {goal.goal.name}'
                )
            goal.save()

        # Update Duration Goals
        duration_goals = UserGoal.objects.filter(
            user=participant,
            status='ACTIVE',
            goal__goal_type='DURATION_MINUTES'
        )
        for goal in duration_goals:
            goal.current_value = participant.total_workout_minutes
            if goal.current_value >= goal.target_value:
                goal.status = 'COMPLETED'
                goal.completed_at = timezone.now()

                Notification.objects.create(
                    user=participant,
                    notification_type='GOAL_COMPLETED',
                    title='Obiectiv Completat!',
                    message=f'Ai completat obiectivul: {goal.goal.name}'
                )
            goal.save()

        # Update Specific Type Goals
        specific_goals = UserGoal.objects.filter(
            user=participant,
            status='ACTIVE',
            goal__goal_type='SPECIFIC_TYPE',
            goal__specific_workout_type=session.workout_type
        )
        for goal in specific_goals:
            goal.current_value += 1
            if goal.current_value >= goal.target_value:
                goal.status = 'COMPLETED'
                goal.completed_at = timezone.now()

                Notification.objects.create(
                    user=participant,
                    notification_type='GOAL_COMPLETED',
                    title='Obiectiv Completat!',
                    message=f'Ai completat obiectivul: {goal.goal.name}'
                )
            goal.save()

        # Check and unlock achievements
        check_and_unlock_achievements(participant)

        # Create system message in group chat
        try:
            conversation = session.conversation
            Message.objects.create(
                conversation=conversation,
                sender=None,  # System message
                message_type='SYSTEM',
                text=f"{participant.user.username} a completat sesiunea"
            )
        except:
            pass  # If conversation doesn't exist, skip


def check_and_unlock_achievements(user_profile):
    """
    Check if user has unlocked any new achievements
    """
    # Get all active achievements not yet unlocked by this user
    unlocked_achievement_ids = user_profile.achievements.values_list('achievement_id', flat=True)
    available_achievements = Achievement.objects.filter(
        is_active=True
    ).exclude(id__in=unlocked_achievement_ids)

    for achievement in available_achievements:
        should_unlock = False

        if achievement.achievement_type == 'TOTAL_WORKOUTS':
            if user_profile.nr_antrenamente >= achievement.required_value:
                should_unlock = True

        elif achievement.achievement_type == 'STREAK_RECORD':
            if user_profile.longest_streak >= achievement.required_value:
                should_unlock = True

        elif achievement.achievement_type == 'RATING_AVERAGE':
            if user_profile.rating >= Decimal(str(achievement.required_value)):
                should_unlock = True

        elif achievement.achievement_type == 'SESSIONS_ORGANIZED':
            organized_count = Session.objects.filter(
                organizer=user_profile,
                status='COMPLETED'
            ).count()
            if organized_count >= achievement.required_value:
                should_unlock = True

        if should_unlock:
            # Unlock achievement
            UserAchievement.objects.create(
                user=user_profile,
                achievement=achievement
            )

            # Create notification
            Notification.objects.create(
                user=user_profile,
                notification_type='ACHIEVEMENT_UNLOCKED',
                title='Achievement Deblocat!',
                message=f'Ai deblocat achievement-ul: {achievement.name}'
            )


@receiver(post_save, sender=Rating)
def update_user_rating(sender, instance, created, **kwargs):
    """
    Recalculate user's average rating when they receive a new rating
    """
    if created:
        rated_user = instance.rated_user

        # Get all ratings for this user
        all_ratings = Rating.objects.filter(rated_user=rated_user)
        avg_rating = all_ratings.aggregate(models.Avg('rating'))['rating__avg']

        if avg_rating:
            rated_user.rating = round(Decimal(str(avg_rating)), 2)
            rated_user.save()

            # Check if this unlocks any rating-based achievements
            check_and_unlock_achievements(rated_user)

            # Create notification
            Notification.objects.create(
                user=rated_user,
                notification_type='RATING_RECEIVED',
                title='Ai primit un rating nou!',
                message=f'{instance.rater.user.username} te-a evaluat cu {instance.rating} stele',
                related_user=instance.rater
            )


# Import models at the end to avoid circular imports
from django.db import models
