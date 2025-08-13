from django.conf import settings
from .models import ToolUsage
from .utils.analytics import get_usage_stats


def datapilot_context(request):
    """Add DataPilot-specific context to all templates"""
    context = {
        'datapilot_version': '1.0.0',
        'ai_available': hasattr(settings, 'DEEPSEEK_API_KEY') and settings.DEEPSEEK_API_KEY,
        'tools_list': [
            {
                'name': 'Data Janitor',
                'slug': 'data-janitor',
                'description': 'AI-powered data cleaning and quality analysis',
                'icon': 'fas fa-broom'
            },
            {
                'name': 'Feature Suggester',
                'slug': 'feature-suggester',
                'description': 'Generate ML feature engineering recommendations',
                'icon': 'fas fa-lightbulb'
            },
            {
                'name': 'ML Debugger',
                'slug': 'ml-debugger',
                'description': 'Debug and optimize ML model performance',
                'icon': 'fas fa-bug'
            },
            {
                'name': 'SQL Translator',
                'slug': 'sql-translator',
                'description': 'Translate SQL between database dialects',
                'icon': 'fas fa-language'
            },
            {
                'name': 'Metrics Designer',
                'slug': 'metrics-designer',
                'description': 'Design business KPIs with SQL generation',
                'icon': 'fas fa-chart-line'
            }
        ]
    }
    
    # Add user-specific context if authenticated
    if request.user.is_authenticated:
        context.update({
            'user_usage_stats': get_usage_stats(request.user, days=7),
            'user_job_count': request.user.datacleaningjob_set.count() if hasattr(request.user, 'datacleaningjob_set') else 0,
        })
    
    return context