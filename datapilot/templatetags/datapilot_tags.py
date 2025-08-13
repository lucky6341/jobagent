from django import template
from django.utils.safestring import mark_safe
from django.utils.html import format_html
from ..models import DataCleaningJob, ToolUsage
import json

register = template.Library()


@register.filter
def quality_score_color(score):
    """Return CSS class based on quality score"""
    if score >= 80:
        return 'text-success'
    elif score >= 60:
        return 'text-warning'
    else:
        return 'text-danger'


@register.filter
def format_file_size(size_bytes):
    """Format file size in human readable format"""
    if not size_bytes:
        return "0 B"
    
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


@register.filter
def format_processing_time(seconds):
    """Format processing time in human readable format"""
    if not seconds:
        return "N/A"
    
    if seconds < 1:
        return f"{seconds*1000:.0f}ms"
    elif seconds < 60:
        return f"{seconds:.1f}s"
    else:
        minutes = int(seconds // 60)
        remaining_seconds = seconds % 60
        return f"{minutes}m {remaining_seconds:.0f}s"


@register.filter
def json_pretty(value):
    """Pretty print JSON data"""
    try:
        if isinstance(value, str):
            value = json.loads(value)
        return mark_safe(f"<pre>{json.dumps(value, indent=2)}</pre>")
    except (json.JSONDecodeError, TypeError):
        return str(value)


@register.inclusion_tag('datapilot/includes/tool_card.html')
def tool_card(tool_name, tool_slug, description, icon, stats=None):
    """Render a tool card component"""
    return {
        'tool_name': tool_name,
        'tool_slug': tool_slug,
        'description': description,
        'icon': icon,
        'stats': stats or {}
    }


@register.inclusion_tag('datapilot/includes/quality_gauge.html')
def quality_gauge(score, size='medium'):
    """Render a quality score gauge"""
    return {
        'score': score,
        'size': size,
        'color_class': quality_score_color(score)
    }


@register.simple_tag
def get_tool_usage_count(user, tool_type, days=30):
    """Get usage count for a specific tool and user"""
    from datetime import timedelta
    from django.utils import timezone
    
    if not user.is_authenticated:
        return 0
    
    return ToolUsage.objects.filter(
        user=user,
        tool_type=tool_type,
        created_at__gte=timezone.now() - timedelta(days=days)
    ).count()


@register.simple_tag
def datapilot_breadcrumb(current_page, parent_page=None):
    """Generate breadcrumb navigation"""
    breadcrumbs = [
        {'name': 'DataPilot', 'url': '/datapilot/'}
    ]
    
    if parent_page:
        breadcrumbs.append(parent_page)
    
    breadcrumbs.append({'name': current_page, 'url': None})
    
    return breadcrumbs