from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import DataCleaningJob, ToolUsage, AIToolFeedback
import json


@admin.register(DataCleaningJob)
class DataCleaningJobAdmin(admin.ModelAdmin):
    list_display = [
        'job_id', 'tool_type', 'user', 'status', 
        'quality_score_display', 'created_at', 'processing_time_display'
    ]
    list_filter = ['tool_type', 'status', 'created_at', 'is_public']
    search_fields = ['job_id', 'user__username', 'user__email']
    readonly_fields = [
        'job_id', 'created_at', 'updated_at', 'processing_time',
        'analysis_preview', 'recommendations_preview'
    ]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('job_id', 'user', 'tool_type', 'status')
        }),
        ('Files', {
            'fields': ('original_file', 'cleaned_file')
        }),
        ('Processing Results', {
            'fields': ('analysis_preview', 'recommendations_preview', 'cleaning_script'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at', 'processing_time', 'is_public', 'view_count'),
            'classes': ('collapse',)
        }),
    )
    
    def quality_score_display(self, obj):
        score = obj.get_quality_score()
        if score >= 80:
            color = 'green'
        elif score >= 60:
            color = 'orange'
        else:
            color = 'red'
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}/100</span>',
            color, score
        )
    quality_score_display.short_description = 'Quality Score'
    
    def processing_time_display(self, obj):
        if obj.processing_time:
            return f"{obj.processing_time:.2f}s"
        return "-"
    processing_time_display.short_description = 'Processing Time'
    
    def analysis_preview(self, obj):
        if obj.analysis_report:
            analysis = obj.analysis_report.get('analysis', {})
            basic_info = analysis.get('basic_info', {})
            return format_html(
                '<strong>Rows:</strong> {}<br>'
                '<strong>Columns:</strong> {}<br>'
                '<strong>Quality Score:</strong> {}/100<br>'
                '<strong>Missing Data:</strong> {:.1f}%',
                basic_info.get('total_rows', 0),
                basic_info.get('total_columns', 0),
                analysis.get('quality_score', 0),
                basic_info.get('duplicate_percentage', 0)
            )
        return "No analysis data"
    analysis_preview.short_description = 'Analysis Summary'
    
    def recommendations_preview(self, obj):
        if obj.ai_recommendations:
            actions = obj.ai_recommendations.get('priority_actions', [])
            if actions:
                return format_html(
                    '<strong>Recommendations:</strong> {}<br>'
                    '<strong>Expected Improvement:</strong> {}',
                    len(actions),
                    obj.ai_recommendations.get('expected_improvement', 'N/A')
                )
        return "No recommendations"
    recommendations_preview.short_description = 'AI Recommendations'


@admin.register(ToolUsage)
class ToolUsageAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'tool_type', 'success', 'processing_time_display', 
        'input_size_display', 'created_at'
    ]
    list_filter = ['tool_type', 'success', 'created_at']
    search_fields = ['user__username', 'session_id', 'ip_address']
    readonly_fields = ['created_at']
    
    def processing_time_display(self, obj):
        if obj.processing_time:
            return f"{obj.processing_time:.2f}s"
        return "-"
    processing_time_display.short_description = 'Processing Time'
    
    def input_size_display(self, obj):
        if obj.input_size:
            if obj.input_size > 1024 * 1024:
                return f"{obj.input_size / (1024 * 1024):.1f} MB"
            elif obj.input_size > 1024:
                return f"{obj.input_size / 1024:.1f} KB"
            else:
                return f"{obj.input_size} B"
        return "-"
    input_size_display.short_description = 'Input Size'


@admin.register(AIToolFeedback)
class AIToolFeedbackAdmin(admin.ModelAdmin):
    list_display = ['job', 'user', 'rating', 'created_at']
    list_filter = ['rating', 'created_at', 'job__tool_type']
    search_fields = ['job__job_id', 'user__username', 'comment']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Feedback Information', {
            'fields': ('job', 'user', 'rating')
        }),
        ('Comments', {
            'fields': ('comment', 'suggested_improvements')
        }),
        ('Metadata', {
            'fields': ('helpful_features', 'created_at'),
            'classes': ('collapse',)
        }),
    )