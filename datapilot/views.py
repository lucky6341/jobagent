from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.generic import ListView, DetailView
from django.db.models import Count, Avg
from django.utils import timezone
import json
import uuid
import os
import pandas as pd
from datetime import timedelta

from .models import DataCleaningJob, ToolUsage, AIToolFeedback
from .utils.data_cleaner import DataCleaner
from .utils.ai_client import DeepSeekClient
from .utils.analytics import track_tool_usage


def index(request):
    """DataPilot homepage with tool overview"""
    context = {
        'page_title': 'DataPilot - AI Data Science Toolkit',
        'meta_description': 'Professional AI-powered data science tools for cleaning, feature engineering, ML debugging, and more.',
        'tools_count': 5,
        'recent_jobs': DataCleaningJob.objects.filter(is_public=True)[:6] if request.user.is_authenticated else [],
    }
    return render(request, 'datapilot/index.html', context)


def dashboard(request):
    """User dashboard showing recent jobs and usage stats"""
    if not request.user.is_authenticated:
        return render(request, 'datapilot/dashboard_anonymous.html')
    
    # Get user's recent jobs
    recent_jobs = DataCleaningJob.objects.filter(user=request.user)[:10]
    
    # Get usage statistics
    usage_stats = ToolUsage.objects.filter(
        user=request.user,
        created_at__gte=timezone.now() - timedelta(days=30)
    ).values('tool_type').annotate(count=Count('id'))
    
    context = {
        'page_title': 'Dashboard - DataPilot',
        'recent_jobs': recent_jobs,
        'usage_stats': usage_stats,
        'total_jobs': DataCleaningJob.objects.filter(user=request.user).count(),
    }
    return render(request, 'datapilot/dashboard.html', context)


# ===== Data Janitor Views ===== #

def data_janitor_home(request):
    """Data Janitor tool homepage"""
    context = {
        'page_title': 'Data Janitor - AI Data Cleaning Tool',
        'meta_description': 'Upload CSV/Excel files and get AI-powered cleaning suggestions with pandas code.',
        'tool_name': 'Data Janitor',
        'tool_description': 'AI-powered data cleaning and quality analysis',
    }
    return render(request, 'datapilot/data_janitor/home.html', context)


@csrf_exempt
@require_http_methods(["POST"])
def upload_and_analyze(request):
    """Upload file and perform initial analysis"""
    try:
        # Track usage
        track_tool_usage(request, 'data_janitor', request.FILES.get('file'))
        
        if 'file' not in request.FILES:
            return JsonResponse({'error': 'No file uploaded'}, status=400)
        
        uploaded_file = request.FILES['file']
        
        # Validate file
        if uploaded_file.size > 10 * 1024 * 1024:  # 10MB limit
            return JsonResponse({'error': 'File too large. Maximum size is 10MB.'}, status=400)
        
        allowed_extensions = ['.csv', '.xlsx', '.xls', '.json']
        if not any(uploaded_file.name.lower().endswith(ext) for ext in allowed_extensions):
            return JsonResponse({'error': 'Invalid file type. Supported: CSV, Excel, JSON'}, status=400)
        
        # Generate unique job ID
        job_id = str(uuid.uuid4())[:8]
        
        # Save file
        file_path = default_storage.save(f'datapilot/uploads/original/{job_id}_{uploaded_file.name}', uploaded_file)
        
        # Create job record
        job = DataCleaningJob.objects.create(
            job_id=job_id,
            user=request.user if request.user.is_authenticated else None,
            tool_type='data_janitor',
            original_file=file_path,
            status='processing'
        )
        
        # Analyze data
        start_time = timezone.now()
        cleaner = DataCleaner(file_path=default_storage.path(file_path))
        
        if not cleaner.load_data():
            job.status = 'failed'
            job.error_message = 'Failed to load data file'
            job.save()
            return JsonResponse({'error': 'Failed to load data file'}, status=400)
        
        # Perform analysis
        analysis = cleaner.analyze_data_quality()
        
        # Get AI recommendations
        ai_client = DeepSeekClient()
        ai_recommendations = ai_client.generate_cleaning_strategy(analysis)
        
        # Calculate processing time
        processing_time = (timezone.now() - start_time).total_seconds()
        
        # Save analysis results
        job.analysis_report = {
            'analysis': analysis,
            'ai_recommendations': ai_recommendations
        }
        job.ai_recommendations = ai_recommendations
        job.status = 'completed'
        job.processing_time = processing_time
        job.save()
        
        # Prepare response data
        response_data = {
            'job_id': job_id,
            'analysis': analysis,
            'ai_recommendations': ai_recommendations,
            'preview_data': cleaner.df.head(10).to_dict('records'),
            'column_names': list(cleaner.df.columns),
            'processing_time': processing_time
        }
        
        return JsonResponse(response_data)
        
    except Exception as e:
        return JsonResponse({'error': f'Analysis failed: {str(e)}'}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def clean_data(request):
    """Apply comprehensive cleaning operations"""
    try:
        data = json.loads(request.body)
        job_id = data.get('job_id')
        cleaning_options = data.get('cleaning_options', {})
        
        # Get job
        job = get_object_or_404(DataCleaningJob, job_id=job_id)
        
        # Load and clean data
        cleaner = DataCleaner(file_path=default_storage.path(job.original_file.name))
        
        if not cleaner.load_data():
            return JsonResponse({'error': 'Failed to load original data'}, status=400)
        
        # Apply cleaning
        cleaned_df, cleaning_code, cleaning_summary = cleaner.clean_data(cleaning_options)
        
        if cleaned_df is None:
            return JsonResponse({'error': 'Data cleaning failed'}, status=500)
        
        # Save cleaned data
        cleaned_filename = f'cleaned_{job_id}.csv'
        cleaned_path = f'datapilot/uploads/cleaned/{cleaned_filename}'
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(default_storage.path(cleaned_path)), exist_ok=True)
        
        # Convert DataFrame to CSV and save
        csv_buffer = cleaned_df.to_csv(index=False)
        cleaned_file_path = default_storage.save(cleaned_path, ContentFile(csv_buffer.encode('utf-8')))
        
        # Update job
        job.cleaned_file = cleaned_file_path
        job.cleaning_script = cleaning_code
        job.cleaning_options = cleaning_options
        job.save()
        
        # Analyze cleaned data quality
        cleaned_analysis = DataCleaner(df=cleaned_df).analyze_data_quality()
        
        response_data = {
            'job_id': job_id,
            'cleaning_summary': cleaning_summary,
            'cleaned_analysis': cleaned_analysis,
            'improvement': {
                'original_quality': job.analysis_report['analysis']['quality_score'],
                'cleaned_quality': cleaned_analysis['quality_score'],
                'improvement_pct': round(cleaned_analysis['quality_score'] - job.analysis_report['analysis']['quality_score'], 1)
            },
            'preview_cleaned': cleaned_df.head(10).to_dict('records')
        }
        
        return JsonResponse(response_data)
        
    except Exception as e:
        return JsonResponse({'error': f'Cleaning failed: {str(e)}'}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def apply_individual_fix(request):
    """Apply a single data quality fix"""
    try:
        data = json.loads(request.body)
        job_id = data.get('job_id')
        fix_action = data.get('fix_action')
        fix_parameters = data.get('parameters', {})
        
        # Get job
        job = get_object_or_404(DataCleaningJob, job_id=job_id)
        
        # Load original data
        cleaner = DataCleaner(file_path=default_storage.path(job.original_file.name))
        if not cleaner.load_data():
            return JsonResponse({'error': 'Failed to load original data'}, status=400)
        
        # Apply specific fix
        result = cleaner.apply_individual_fix(fix_action, fix_parameters)
        
        if result['success']:
            return JsonResponse({
                'success': True,
                'message': result['message'],
                'affected_rows': result.get('affected_rows', 0),
                'preview': result.get('preview', [])
            })
        else:
            return JsonResponse({'error': result['message']}, status=400)
            
    except Exception as e:
        return JsonResponse({'error': f'Fix application failed: {str(e)}'}, status=500)


def job_detail(request, job_id):
    """Detailed view of a specific job"""
    job = get_object_or_404(DataCleaningJob, job_id=job_id)
    
    # Increment view count
    job.view_count += 1
    job.save(update_fields=['view_count'])
    
    context = {
        'job': job,
        'page_title': f'Job {job_id} - {job.get_tool_type_display()}',
    }
    return render(request, 'datapilot/job_detail.html', context)


@require_http_methods(["GET"])
def download_cleaned_data(request, job_id):
    """Download cleaned data file"""
    try:
        job = get_object_or_404(DataCleaningJob, job_id=job_id)
        
        if not job.cleaned_file:
            return JsonResponse({'error': 'Cleaned file not available. Please run data cleaning first.'}, status=404)
        
        # Check if file exists
        file_path = default_storage.path(job.cleaned_file.name)
        if not os.path.exists(file_path):
            return JsonResponse({'error': 'Cleaned file not found on disk.'}, status=404)
        
        with open(file_path, 'rb') as f:
            response = HttpResponse(f.read(), content_type='text/csv')
            response['Content-Disposition'] = f'attachment; filename="cleaned_data_{job_id}.csv"'
            return response
            
    except Exception as e:
        return JsonResponse({'error': f'Download failed: {str(e)}'}, status=500)


@require_http_methods(["GET"])
def download_cleaning_script(request, job_id):
    """Download Python cleaning script"""
    try:
        job = get_object_or_404(DataCleaningJob, job_id=job_id)
        
        if not job.cleaning_script:
            return JsonResponse({'error': 'Cleaning script not available'}, status=404)
        
        response = HttpResponse(job.cleaning_script, content_type='text/plain')
        response['Content-Disposition'] = f'attachment; filename="cleaning_script_{job_id}.py"'
        return response
        
    except Exception as e:
        return JsonResponse({'error': f'Download failed: {str(e)}'}, status=500)


# ===== Feature Suggester Views ===== #

def feature_suggester_home(request):
    """Feature Suggester tool homepage"""
    context = {
        'page_title': 'Feature Suggester - AI Feature Engineering',
        'meta_description': 'Generate domain-specific feature engineering recommendations with AI.',
        'tool_name': 'Feature Suggester',
    }
    return render(request, 'datapilot/feature_suggester/home.html', context)


@csrf_exempt
@require_http_methods(["POST"])
def generate_features(request):
    """Generate feature engineering suggestions"""
    try:
        # Track usage
        track_tool_usage(request, 'feature_suggester')
        
        data = json.loads(request.body)
        dataset_info = data.get('dataset_info', {})
        domain = data.get('domain', 'general')
        target_variable = data.get('target_variable', '')
        
        # Get AI recommendations for feature engineering
        ai_client = DeepSeekClient()
        feature_suggestions = ai_client.generate_feature_suggestions(dataset_info, domain, target_variable)
        
        return JsonResponse({
            'suggestions': feature_suggestions,
            'domain': domain,
            'target_variable': target_variable
        })
        
    except Exception as e:
        return JsonResponse({'error': f'Feature generation failed: {str(e)}'}, status=500)


def export_features(request, job_id):
    """Export feature engineering code as Python script"""
    # Implementation for exporting features
    pass


# ===== ML Debugger Views ===== #

def ml_debugger_home(request):
    """ML Performance Debugger homepage"""
    context = {
        'page_title': 'ML Performance Debugger - AI Model Optimization',
        'meta_description': 'Debug and optimize machine learning models with AI-powered analysis.',
        'tool_name': 'ML Performance Debugger',
    }
    return render(request, 'datapilot/ml_debugger/home.html', context)


@csrf_exempt
@require_http_methods(["POST"])
def debug_ml_model(request):
    """Debug ML model performance"""
    try:
        # Track usage
        track_tool_usage(request, 'ml_debugger')
        
        data = json.loads(request.body)
        metrics = data.get('metrics', {})
        model_type = data.get('model_type', 'general')
        problem_type = data.get('problem_type', 'classification')
        
        # Get AI debugging recommendations
        ai_client = DeepSeekClient()
        debug_results = ai_client.debug_ml_performance(metrics, model_type, problem_type)
        
        return JsonResponse({
            'debug_results': debug_results,
            'model_type': model_type,
            'problem_type': problem_type
        })
        
    except Exception as e:
        return JsonResponse({'error': f'ML debugging failed: {str(e)}'}, status=500)


def export_debug_recommendations(request, job_id):
    """Export debugging recommendations as report"""
    # Implementation for exporting debug recommendations
    pass


# ===== SQL Translator Views ===== #

def sql_translator_home(request):
    """SQL Translator homepage"""
    context = {
        'page_title': 'SQL Translator - Database Query Translation',
        'meta_description': 'Translate SQL queries between different database dialects.',
        'tool_name': 'SQL Translator',
    }
    return render(request, 'datapilot/sql_translator/home.html', context)


@csrf_exempt
@require_http_methods(["POST"])
def translate_sql_query(request):
    """Translate SQL between database dialects"""
    try:
        # Track usage
        track_tool_usage(request, 'sql_translator')
        
        data = json.loads(request.body)
        query = data.get('query', '')
        source_dialect = data.get('source_dialect', 'mysql')
        target_dialect = data.get('target_dialect', 'postgresql')
        
        if not query.strip():
            return JsonResponse({'error': 'SQL query is required'}, status=400)
        
        # Get AI translation
        ai_client = DeepSeekClient()
        translation_results = ai_client.translate_sql(query, source_dialect, target_dialect)
        
        return JsonResponse({
            'translation': translation_results,
            'source_dialect': source_dialect,
            'target_dialect': target_dialect
        })
        
    except Exception as e:
        return JsonResponse({'error': f'SQL translation failed: {str(e)}'}, status=500)


def translation_history(request):
    """Show user's SQL translation history"""
    # Implementation for translation history
    pass


# ===== Business Metrics Designer Views ===== #

def metrics_designer_home(request):
    """Business Metrics Designer homepage"""
    context = {
        'page_title': 'Business Metrics Designer - AI KPI Creation',
        'meta_description': 'Design custom business metrics and KPIs with AI-powered SQL generation.',
        'tool_name': 'Business Metrics Designer',
    }
    return render(request, 'datapilot/metrics_designer/home.html', context)


@csrf_exempt
@require_http_methods(["POST"])
def design_metrics(request):
    """Design business metrics and KPIs"""
    try:
        # Track usage
        track_tool_usage(request, 'metrics_designer')
        
        data = json.loads(request.body)
        business_goal = data.get('business_goal', '')
        domain = data.get('domain', 'general')
        available_data = data.get('available_data', {})
        
        if not business_goal.strip():
            return JsonResponse({'error': 'Business goal is required'}, status=400)
        
        # Get AI metrics design
        ai_client = DeepSeekClient()
        metrics_results = ai_client.design_business_metrics(business_goal, domain, available_data)
        
        return JsonResponse({
            'metrics': metrics_results,
            'business_goal': business_goal,
            'domain': domain
        })
        
    except Exception as e:
        return JsonResponse({'error': f'Metrics design failed: {str(e)}'}, status=500)


def export_dashboard_config(request, job_id):
    """Export dashboard configuration"""
    # Implementation for exporting dashboard config
    pass


# ===== API Views ===== #

@require_http_methods(["GET"])
def api_usage_stats(request):
    """API endpoint for usage statistics"""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)
    
    # Get usage stats for the last 30 days
    stats = ToolUsage.objects.filter(
        user=request.user,
        created_at__gte=timezone.now() - timedelta(days=30)
    ).values('tool_type').annotate(
        count=Count('id'),
        avg_processing_time=Avg('processing_time')
    )
    
    return JsonResponse({'usage_stats': list(stats)})


@csrf_exempt
@require_http_methods(["POST"])
def api_submit_feedback(request):
    """API endpoint for submitting feedback"""
    try:
        data = json.loads(request.body)
        job_id = data.get('job_id')
        rating = data.get('rating')
        comment = data.get('comment', '')
        
        job = get_object_or_404(DataCleaningJob, job_id=job_id)
        
        feedback, created = AIToolFeedback.objects.get_or_create(
            job=job,
            user=request.user if request.user.is_authenticated else None,
            defaults={
                'rating': rating,
                'comment': comment
            }
        )
        
        if not created:
            feedback.rating = rating
            feedback.comment = comment
            feedback.save()
        
        return JsonResponse({'success': True, 'message': 'Feedback submitted successfully'})
        
    except Exception as e:
        return JsonResponse({'error': f'Feedback submission failed: {str(e)}'}, status=500)


@require_http_methods(["GET"])
def api_job_status(request, job_id):
    """API endpoint for checking job status"""
    try:
        job = get_object_or_404(DataCleaningJob, job_id=job_id)
        
        return JsonResponse({
            'job_id': job_id,
            'status': job.status,
            'tool_type': job.tool_type,
            'created_at': job.created_at.isoformat(),
            'processing_time': job.processing_time,
            'quality_score': job.get_quality_score()
        })
        
    except Exception as e:
        return JsonResponse({'error': f'Status check failed: {str(e)}'}, status=500)