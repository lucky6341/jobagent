from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import json
import uuid
import os
import pandas as pd
from .models import DataCleaningJob
from .utils.data_cleaner import DataCleaner
from .utils.ai_client import DeepSeekClient

def index(request):
    """Homepage view for AI Data Tools"""
    return render(request, 'tools/index.html')

def data_janitor_home(request):
    """Main data janitor page"""
    return render(request, 'tools/data_janitor.html')

@csrf_exempt
@require_http_methods(["POST"])
def upload_and_analyze(request):
    """Upload file and perform initial analysis"""
    try:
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
        file_path = default_storage.save(f'uploads/original/{job_id}_{uploaded_file.name}', uploaded_file)
        
        # Create job record
        job = DataCleaningJob.objects.create(
            job_id=job_id,
            original_file=file_path,
            status='processing'
        )
        
        # Analyze data
        cleaner = DataCleaner(file_path=default_storage.path(file_path))
        
        if not cleaner.load_data():
            job.status = 'failed'
            job.save()
            return JsonResponse({'error': 'Failed to load data file'}, status=400)
        
        # Perform analysis
        analysis = cleaner.analyze_data_quality()
        
        # Get AI recommendations
        ai_client = DeepSeekClient()
        ai_recommendations = ai_client.generate_cleaning_strategy(analysis)
        
        # Save analysis results
        job.analysis_report = {
            'analysis': analysis,
            'ai_recommendations': ai_recommendations
        }
        job.status = 'completed'
        job.save()
        
        # Prepare response data
        response_data = {
            'job_id': job_id,
            'analysis': analysis,
            'ai_recommendations': ai_recommendations,
            'preview_data': cleaner.df.head(10).to_dict('records'),
            'column_names': list(cleaner.df.columns)
        }
        
        return JsonResponse(response_data)
        
    except Exception as e:
        return JsonResponse({'error': f'Analysis failed: {str(e)}'}, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def clean_data(request):
    """Apply cleaning operations"""
    try:
        data = json.loads(request.body)
        job_id = data.get('job_id')
        cleaning_options = data.get('cleaning_options', {})
        
        # Get job
        try:
            job = DataCleaningJob.objects.get(job_id=job_id)
        except DataCleaningJob.DoesNotExist:
            return JsonResponse({'error': 'Job not found'}, status=404)
        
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
        cleaned_path = f'uploads/cleaned/{cleaned_filename}'
        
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

@require_http_methods(["GET"])
def download_cleaned_data(request, job_id):
    """Download cleaned data file"""
    try:
        job = DataCleaningJob.objects.get(job_id=job_id)
        
        if not job.cleaned_file:
            return JsonResponse({'error': 'Cleaned file not available'}, status=404)
        
        file_path = default_storage.path(job.cleaned_file.name)
        
        with open(file_path, 'rb') as f:
            response = HttpResponse(f.read(), content_type='text/csv')
            response['Content-Disposition'] = f'attachment; filename="cleaned_data_{job_id}.csv"'
            return response
            
    except DataCleaningJob.DoesNotExist:
        return JsonResponse({'error': 'Job not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': f'Download failed: {str(e)}'}, status=500)

@require_http_methods(["GET"])
def download_cleaning_script(request, job_id):
    """Download Python cleaning script"""
    try:
        job = DataCleaningJob.objects.get(job_id=job_id)
        
        if not job.cleaning_script:
            return JsonResponse({'error': 'Cleaning script not available'}, status=404)
        
        response = HttpResponse(job.cleaning_script, content_type='text/plain')
        response['Content-Disposition'] = f'attachment; filename="cleaning_script_{job_id}.py"'
        return response
        
    except DataCleaningJob.DoesNotExist:
        return JsonResponse({'error': 'Job not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': f'Download failed: {str(e)}'}, status=500)
