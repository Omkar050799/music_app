"""
Management command to set up periodic Celery tasks
Run this once to configure periodic recommendation refresh
"""
from django.core.management.base import BaseCommand
from django_celery_beat.models import PeriodicTask, IntervalSchedule
from django.utils import timezone


class Command(BaseCommand):
    help = 'Set up periodic tasks for recommendation refresh'

    def add_arguments(self, parser):
        parser.add_argument(
            '--interval',
            type=int,
            default=24,
            help='Refresh interval in hours (default: 24)',
        )

    def handle(self, *args, **options):
        interval_hours = options['interval']
        
        # Create or get interval schedule (every X hours)
        schedule, created = IntervalSchedule.objects.get_or_create(
            every=interval_hours,
            period=IntervalSchedule.HOURS,
        )
        
        if created:
            self.stdout.write(
                self.style.SUCCESS(f'Created interval schedule: every {interval_hours} hours')
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(f'Using existing interval schedule: every {interval_hours} hours')
            )

        # Create or update periodic task
        task, created = PeriodicTask.objects.get_or_create(
            name='Refresh All User Recommendations',
            defaults={
                'task': 'music_app.tasks.refresh_all_user_recommendations',
                'interval': schedule,
                'enabled': True,
                'description': f'Periodically refresh Spotify recommendations for all active users every {interval_hours} hours',
            }
        )
        
        if created:
            self.stdout.write(
                self.style.SUCCESS('✓ Created periodic task: Refresh All User Recommendations')
            )
        else:
            # Update existing task
            task.interval = schedule
            task.enabled = True
            task.description = f'Periodically refresh Spotify recommendations for all active users every {interval_hours} hours'
            task.save()
            self.stdout.write(
                self.style.SUCCESS('✓ Updated periodic task: Refresh All User Recommendations')
            )

        self.stdout.write(
            self.style.SUCCESS(
                f'\n✓ Periodic task configured successfully!\n'
                f'  Task: Refresh All User Recommendations\n'
                f'  Schedule: Every {interval_hours} hours\n'
                f'  Status: {"Enabled" if task.enabled else "Disabled"}\n'
                f'\nThe task will run automatically via Celery Beat.'
            )
        )

