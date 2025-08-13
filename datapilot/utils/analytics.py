from django.utils import timezone
from ..models import ToolUsage


def track_tool_usage(request, tool_type, uploaded_file=None):
    """Track tool usage for analytics and rate limiting"""
    try:
        input_size = uploaded_file.size if uploaded_file else len(str(request.body))
        
        ToolUsage.objects.create(
            user=request.user if request.user.is_authenticated else None,
            tool_type=tool_type,
            session_id=request.session.session_key,
            ip_address=get_client_ip(request),
            input_size=input_size,
            success=True  # Will be updated if processing fails
        )
    except Exception as e:
        # Don't fail the main request if analytics tracking fails
        print(f"Analytics tracking error: {e}")


def get_client_ip(request):
    """Get client IP address from request"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def get_usage_stats(user=None, days=30):
    """Get usage statistics for a user or overall"""
    from django.db.models import Count, Avg
    from datetime import timedelta
    
    queryset = ToolUsage.objects.filter(
        created_at__gte=timezone.now() - timedelta(days=days)
    )
    
    if user:
        queryset = queryset.filter(user=user)
    
    stats = queryset.values('tool_type').annotate(
        count=Count('id'),
        avg_processing_time=Avg('processing_time'),
        success_rate=Count('id', filter=models.Q(success=True)) * 100.0 / Count('id')
    )
    
    return list(stats)