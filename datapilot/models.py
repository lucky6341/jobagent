from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
import uuid
import os


class DataCleaningJob(models.Model):
    """Model for tracking data cleaning jobs"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    TOOL_CHOICES = [
        ('data_janitor', 'Data Janitor'),
        ('feature_suggester', 'Feature Suggester'),
        ('ml_debugger', 'ML Performance Debugger'),
        ('sql_translator', 'SQL Translator'),
        ('metrics_designer', 'Business Metrics Designer'),
    ]
    
    # Core fields
    job_id = models.CharField(max_length=50, unique=True, default=uuid.uuid4)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    tool_type = models.CharField(max_length=20, choices=TOOL_CHOICES, default='data_janitor')
    
    # File handling
    original_file = models.FileField(upload_to='datapilot/uploads/original/', null=True, blank=True)
    cleaned_file = models.FileField(upload_to='datapilot/uploads/cleaned/', null=True, blank=True)
    
    # Processing results
    analysis_report = models.JSONField(default=dict, blank=True)
    cleaning_options = models.JSONField(default=dict, blank=True)
    cleaning_script = models.TextField(null=True, blank=True)
    ai_recommendations = models.JSONField(default=dict, blank=True)
    
    # Status tracking
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    error_message = models.TextField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    processing_time = models.FloatField(null=True, blank=True)  # in seconds
    
    # SEO and analytics
    is_public = models.BooleanField(default=False)
    view_count = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Data Cleaning Job'
        verbose_name_plural = 'Data Cleaning Jobs'
        indexes = [
            models.Index(fields=['job_id']),
            models.Index(fields=['user', 'tool_type']),
            models.Index(fields=['status', 'created_at']),
        ]
    
    def __str__(self):
        return f"Job {self.job_id} - {self.get_tool_type_display()} ({self.status})"
    
    def get_absolute_url(self):
        return reverse('datapilot:job_detail', kwargs={'job_id': self.job_id})
    
    def delete_files(self):
        """Clean up associated files"""
        if self.original_file and os.path.isfile(self.original_file.path):
            os.remove(self.original_file.path)
        if self.cleaned_file and os.path.isfile(self.cleaned_file.path):
            os.remove(self.cleaned_file.path)
    
    def get_quality_score(self):
        """Get data quality score from analysis"""
        return self.analysis_report.get('analysis', {}).get('quality_score', 0)
    
    def get_improvement_percentage(self):
        """Calculate improvement percentage"""
        original_score = self.analysis_report.get('analysis', {}).get('quality_score', 0)
        # This would be calculated after cleaning
        return 0  # Placeholder


class ToolUsage(models.Model):
    """Track tool usage for analytics and rate limiting"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    tool_type = models.CharField(max_length=20, choices=DataCleaningJob.TOOL_CHOICES)
    session_id = models.CharField(max_length=100, null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    
    # Usage metadata
    input_size = models.PositiveIntegerField(null=True, blank=True)  # file size or input length
    processing_time = models.FloatField(null=True, blank=True)
    success = models.BooleanField(default=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Tool Usage'
        verbose_name_plural = 'Tool Usage Records'
        indexes = [
            models.Index(fields=['user', 'tool_type']),
            models.Index(fields=['created_at']),
            models.Index(fields=['session_id']),
        ]
    
    def __str__(self):
        user_str = self.user.username if self.user else f"Anonymous ({self.session_id[:8]})"
        return f"{user_str} - {self.get_tool_type_display()} at {self.created_at}"


class AIToolFeedback(models.Model):
    """Collect user feedback on AI tool performance"""
    
    RATING_CHOICES = [
        (1, 'Poor'),
        (2, 'Fair'),
        (3, 'Good'),
        (4, 'Very Good'),
        (5, 'Excellent'),
    ]
    
    job = models.OneToOneField(DataCleaningJob, on_delete=models.CASCADE, related_name='feedback')
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    
    # Feedback data
    rating = models.PositiveSmallIntegerField(choices=RATING_CHOICES)
    comment = models.TextField(blank=True)
    helpful_features = models.JSONField(default=list, blank=True)
    suggested_improvements = models.TextField(blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'AI Tool Feedback'
        verbose_name_plural = 'AI Tool Feedback'
    
    def __str__(self):
        return f"Feedback for {self.job.job_id} - {self.rating}/5 stars"