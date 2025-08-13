from django.urls import path, include
from . import views

app_name = 'datapilot'

# Main tool URLs
urlpatterns = [
    # Main pages
    path('', views.index, name='index'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Data Janitor URLs
    path('data-janitor/', include([
        path('', views.data_janitor_home, name='data_janitor_home'),
        path('upload-analyze/', views.upload_and_analyze, name='upload_analyze'),
        path('clean-data/', views.clean_data, name='clean_data'),
        path('apply-fix/', views.apply_individual_fix, name='apply_fix'),
        path('download-cleaned/<str:job_id>/', views.download_cleaned_data, name='download_cleaned'),
        path('download-script/<str:job_id>/', views.download_cleaning_script, name='download_script'),
        path('job/<str:job_id>/', views.job_detail, name='job_detail'),
    ])),
    
    # Feature Suggester URLs
    path('feature-suggester/', include([
        path('', views.feature_suggester_home, name='feature_suggester_home'),
        path('generate/', views.generate_features, name='generate_features'),
        path('export/<str:job_id>/', views.export_features, name='export_features'),
    ])),
    
    # ML Debugger URLs
    path('ml-debugger/', include([
        path('', views.ml_debugger_home, name='ml_debugger_home'),
        path('debug/', views.debug_ml_model, name='debug_ml_model'),
        path('export-recommendations/<str:job_id>/', views.export_debug_recommendations, name='export_debug_recommendations'),
    ])),
    
    # SQL Translator URLs
    path('sql-translator/', include([
        path('', views.sql_translator_home, name='sql_translator_home'),
        path('translate/', views.translate_sql_query, name='translate_sql_query'),
        path('history/', views.translation_history, name='translation_history'),
    ])),
    
    # Business Metrics Designer URLs
    path('metrics-designer/', include([
        path('', views.metrics_designer_home, name='metrics_designer_home'),
        path('design/', views.design_metrics, name='design_metrics'),
        path('export-dashboard/<str:job_id>/', views.export_dashboard_config, name='export_dashboard_config'),
    ])),
    
    # API endpoints
    path('api/', include([
        path('usage-stats/', views.api_usage_stats, name='api_usage_stats'),
        path('feedback/', views.api_submit_feedback, name='api_submit_feedback'),
        path('job-status/<str:job_id>/', views.api_job_status, name='api_job_status'),
    ])),
]