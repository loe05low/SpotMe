from rest_framework import serializers
from django.contrib.auth.models import User
from .models import UserProfile


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id']


class UserProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    full_name = serializers.ReadOnlyField()
    age = serializers.ReadOnlyField()

    class Meta:
        model = UserProfile
        fields = [
            'id', 'user', 'avatar', 'bio', 'city', 'phone', 'date_of_birth', 'gender',
            'fitness_level', 'rating', 'nr_antrenamente', 'current_streak', 'longest_streak',
            'last_workout_date', 'total_workout_minutes', 'is_verified', 'is_premium',
            'email_verified', 'profile_visibility', 'show_phone', 'created_at', 'updated_at',
            'full_name', 'age'
        ]
        read_only_fields = [
            'rating', 'nr_antrenamente', 'current_streak', 'longest_streak',
            'last_workout_date', 'total_workout_minutes', 'created_at', 'updated_at'
        ]


class UserProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['avatar', 'bio', 'city', 'phone', 'date_of_birth', 'gender', 'fitness_level', 'profile_visibility', 'show_phone']


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    city = serializers.CharField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password_confirm', 'first_name', 'last_name', 'city']

    def validate_username(self, value):
        if len(value) < 3 or len(value) > 30:
            raise serializers.ValidationError("Username must be between 3-30 characters")
        if not value.replace('_', '').isalnum():
            raise serializers.ValidationError("Username can only contain letters, numbers, and underscores")
        return value

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({"password": "Passwords don't match"})

        # Password strength validation
        password = attrs['password']
        if not any(c.isupper() for c in password):
            raise serializers.ValidationError({"password": "Password must contain at least one uppercase letter"})
        if not any(c.islower() for c in password):
            raise serializers.ValidationError({"password": "Password must contain at least one lowercase letter"})
        if not any(c.isdigit() for c in password):
            raise serializers.ValidationError({"password": "Password must contain at least one digit"})

        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        city = validated_data.pop('city')

        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', '')
        )

        # Update the auto-created profile with city
        user.profile.city = city
        user.profile.save()

        return user
