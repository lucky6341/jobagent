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
        try:
            job = DataCleaningJob.objects.get(job_id=job_id)
        except DataCleaningJob.DoesNotExist:
            return JsonResponse({'error': 'Job not found'}, status=404)
        
        # Load original data
        cleaner = DataCleaner(file_path=default_storage.path(job.original_file.name))
        if not cleaner.load_data():
            return JsonResponse({'error': 'Failed to load original data'}, status=400)
        
        # Apply specific fix
        result = cleaner.apply_individual_fix(fix_action, fix_parameters)
        
        if result['success']:
            # Optionally save the fixed data as a new version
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

@require_http_methods(["GET", "HEAD"])
def download_cleaned_data(request, job_id):
    """Download cleaned data file"""
    try:
        job = DataCleaningJob.objects.get(job_id=job_id)
        
        if not job.cleaned_file:
            # If no cleaned file, regenerate it from original data
            try:
                cleaner = DataCleaner(file_path=default_storage.path(job.original_file.name))
                if cleaner.load_data():
                    # Apply basic cleaning
                    cleaned_df, script, summary = cleaner.clean_data(
                        handle_missing=True,
                        missing_strategy='fill_smart',
                        remove_duplicates=True,
                        remove_outliers=False,
                        optimize_dtypes=True
                    )
                    
                    # Save cleaned file
                    cleaned_filename = f'cleaned/cleaned_data_{job_id}.csv'
                    os.makedirs('media/cleaned', exist_ok=True)
                    cleaned_path = os.path.join('media', cleaned_filename)
                    
                    cleaned_df.to_csv(cleaned_path, index=False)
                    
                    # Update job record
                    job.cleaned_file = cleaned_filename
                    job.cleaning_script = script
                    job.save()
                    
                    # Return the file
                    with open(cleaned_path, 'rb') as f:
                        response = HttpResponse(f.read(), content_type='text/csv')
                        response['Content-Disposition'] = f'attachment; filename="cleaned_data_{job_id}.csv"'
                        return response
                else:
                    return JsonResponse({'error': 'Failed to load original data'}, status=500)
                    
            except Exception as e:
                return JsonResponse({'error': f'Failed to generate cleaned data: {str(e)}'}, status=500)
        
        # Check if file exists
        try:
            # Try multiple possible file paths
            possible_paths = [
                default_storage.path(job.cleaned_file.name),
                os.path.join('media', job.cleaned_file.name),
                job.cleaned_file.name if os.path.exists(job.cleaned_file.name) else None
            ]
            
            file_path = None
            for path in possible_paths:
                if path and os.path.exists(path):
                    file_path = path
                    break
            
            if not file_path:
                return JsonResponse({'error': 'Cleaned file not found. Please run data cleaning first.'}, status=404)
                
            with open(file_path, 'rb') as f:
                response = HttpResponse(f.read(), content_type='text/csv')
                response['Content-Disposition'] = f'attachment; filename="cleaned_data_{job_id}.csv"'
                return response
                
        except Exception as e:
            return JsonResponse({'error': f'Error accessing file: {str(e)}'}, status=500)
            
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
            # Generate a basic script if none exists
            script = f'''# Data Cleaning Script for Job {job_id}
# Generated by AI Data Janitor

import pandas as pd
import numpy as np

# Load the data
df = pd.read_csv('your_data_file.csv')

print(f"Original shape: {{df.shape}}")

# Basic cleaning operations
# Remove duplicates
df = df.drop_duplicates()

# Handle missing values
for col in df.columns:
    if df[col].dtype in ['int64', 'float64']:
        df[col] = df[col].fillna(df[col].median())
    else:
        df[col] = df[col].fillna(df[col].mode().iloc[0] if len(df[col].mode()) > 0 else 'Unknown')

# Optimize data types
for col in df.columns:
    if df[col].dtype == 'int64':
        if df[col].min() >= 0 and df[col].max() <= 255:
            df[col] = df[col].astype('uint8')
        elif df[col].min() >= -128 and df[col].max() <= 127:
            df[col] = df[col].astype('int8')

print(f"Cleaned shape: {{df.shape}}")

# Save cleaned data
df.to_csv('cleaned_data.csv', index=False)
print("Data cleaning completed!")
'''
            job.cleaning_script = script
            job.save()
        
        response = HttpResponse(job.cleaning_script, content_type='text/plain')
        response['Content-Disposition'] = f'attachment; filename="cleaning_script_{job_id}.py"'
        return response
        
    except DataCleaningJob.DoesNotExist:
        return JsonResponse({'error': 'Job not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': f'Download failed: {str(e)}'}, status=500)

def feature_suggester_home(request):
    """Feature Suggester tool page"""
    return render(request, 'tools/feature_suggester.html')

@csrf_exempt
@require_http_methods(["POST"])
def generate_features(request):
    """Generate feature engineering suggestions"""
    try:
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

def ml_debugger_home(request):
    """ML Performance Debugger tool page"""
    return render(request, 'tools/ml_debugger.html')

@csrf_exempt
@require_http_methods(["POST"])
def debug_ml_model(request):
    """Debug ML model performance"""
    try:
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

def sql_translator_home(request):
    """SQL Translator tool page"""
    return render(request, 'tools/sql_translator.html')

@csrf_exempt
@require_http_methods(["POST"])
def translate_sql_query(request):
    """Translate SQL between database dialects"""
    try:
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

def metrics_designer_home(request):
    """Business Metrics Designer tool page"""
    return render(request, 'tools/metrics_designer.html')

@csrf_exempt
@require_http_methods(["POST"])
def design_metrics(request):
    """Design business metrics and KPIs"""
    try:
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
