from django.db.models.signals import post_save, pre_delete
from django.dispatch import receiver
from django.core.cache import cache
from .models import DataCleaningJob, ToolUsage


@receiver(post_save, sender=DataCleaningJob)
def job_post_save(sender, instance, created, **kwargs):
    """Handle job creation and updates"""
    if created:
        # Clear cache for user's job list
        if instance.user:
            cache.delete(f'user_jobs_{instance.user.id}')
        
        # Log job creation
        print(f"New DataPilot job created: {instance.job_id} ({instance.tool_type})")
    
    # Update job status cache
    cache.set(f'job_status_{instance.job_id}', instance.status, timeout=3600)


@receiver(pre_delete, sender=DataCleaningJob)
def job_pre_delete(sender, instance, **kwargs):
    """Clean up files before job deletion"""
    try:
        instance.delete_files()
    except Exception as e:
        print(f"Error cleaning up files for job {instance.job_id}: {e}")


@receiver(post_save, sender=ToolUsage)
def tool_usage_post_save(sender, instance, created, **kwargs):
    """Handle tool usage tracking"""
    if created:
        # Update usage statistics cache
        cache_key = f'tool_usage_stats_{instance.user.id if instance.user else "anonymous"}'
        cache.delete(cache_key)
        
        # Log usage for analytics
        print(f"Tool usage tracked: {instance.tool_type} by {instance.user or 'anonymous'}")