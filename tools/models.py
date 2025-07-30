from django.db import models
import json
import os

class DataCleaningJob(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    job_id = models.CharField(max_length=50, unique=True)
    original_file = models.FileField(upload_to='uploads/original/')
    cleaned_file = models.FileField(upload_to='uploads/cleaned/', null=True, blank=True)
    cleaning_script = models.TextField(null=True, blank=True)
    analysis_report = models.JSONField(default=dict)
    cleaning_options = models.JSONField(default=dict)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Job {self.job_id} - {self.status}"
    
    def delete_files(self):
        """Clean up associated files"""
        if self.original_file and os.path.isfile(self.original_file.path):
            os.remove(self.original_file.path)
        if self.cleaned_file and os.path.isfile(self.cleaned_file.path):
            os.remove(self.cleaned_file.path)
