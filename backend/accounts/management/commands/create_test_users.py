from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import UserProfile


class Command(BaseCommand):
    help = 'Creates test users with profiles'

    def handle(self, *args, **options):
        # Create admin user
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser(
                username='admin',
                email='admin@spotme.ro',
                password='admin123',
                first_name='Admin',
                last_name='SpotMe'
            )
            admin.profile.city = 'București'
            admin.profile.fitness_level = 'EXPERT'
            admin.profile.save()
            self.stdout.write(self.style.SUCCESS(f'Created admin user: admin/admin123'))

        # Create test users
        test_users = [
            {'username': 'ion_popescu', 'email': 'ion@example.com', 'first_name': 'Ion', 'last_name': 'Popescu', 'city': 'București', 'level': 'INTERMEDIATE'},
            {'username': 'maria_ionescu', 'email': 'maria@example.com', 'first_name': 'Maria', 'last_name': 'Ionescu', 'city': 'Cluj-Napoca', 'level': 'BEGINNER'},
            {'username': 'andrei_marin', 'email': 'andrei@example.com', 'first_name': 'Andrei', 'last_name': 'Marin', 'city': 'Timișoara', 'level': 'ADVANCED'},
            {'username': 'elena_constantinescu', 'email': 'elena@example.com', 'first_name': 'Elena', 'last_name': 'Constantinescu', 'city': 'București', 'level': 'INTERMEDIATE'},
            {'username': 'george_radulescu', 'email': 'george@example.com', 'first_name': 'George', 'last_name': 'Rădulescu', 'city': 'Iași', 'level': 'BEGINNER'},
        ]

        for user_data in test_users:
            if not User.objects.filter(username=user_data['username']).exists():
                user = User.objects.create_user(
                    username=user_data['username'],
                    email=user_data['email'],
                    password='test123',
                    first_name=user_data['first_name'],
                    last_name=user_data['last_name']
                )
                user.profile.city = user_data['city']
                user.profile.fitness_level = user_data['level']
                user.profile.bio = f"Pasionat de fitness din {user_data['city']}"
                user.profile.save()

                self.stdout.write(self.style.SUCCESS(f'Created test user: {user_data["username"]}/test123'))

        self.stdout.write(self.style.SUCCESS(f'\nTest users created successfully!'))
        self.stdout.write(self.style.WARNING('Default password for all test users: test123'))
