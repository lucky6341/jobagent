from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from datapilot.models import DataCleaningJob


class Command(BaseCommand):
    help = 'Clean up old DataPilot jobs and associated files'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=30,
            help='Delete jobs older than this many days (default: 30)'
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be deleted without actually deleting'
        )
    
    def handle(self, *args, **options):
        days = options['days']
        dry_run = options['dry_run']
        
        cutoff_date = timezone.now() - timedelta(days=days)
        
        old_jobs = DataCleaningJob.objects.filter(
            created_at__lt=cutoff_date,
            status__in=['completed', 'failed']
        )
        
        self.stdout.write(f"Found {old_jobs.count()} jobs older than {days} days")
        
        if dry_run:
            self.stdout.write("DRY RUN - No files will be deleted")
            for job in old_jobs[:10]:  # Show first 10
                self.stdout.write(f"  Would delete: {job.job_id} ({job.created_at})")
            if old_jobs.count() > 10:
                self.stdout.write(f"  ... and {old_jobs.count() - 10} more")
        else:
            deleted_count = 0
            for job in old_jobs:
                try:
                    job.delete_files()
                    job.delete()
                    deleted_count += 1
                except Exception as e:
                    self.stderr.write(f"Error deleting job {job.job_id}: {e}")
            
            self.stdout.write(
                self.style.SUCCESS(f"Successfully deleted {deleted_count} old jobs")
            )