from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('data-janitor/', views.data_janitor_home, name='data_janitor_home'),
    path('data-janitor/upload-analyze/', views.upload_and_analyze, name='upload_analyze'),
    path('data-janitor/clean-data/', views.clean_data, name='clean_data'),
    path('data-janitor/apply-fix/', views.apply_individual_fix, name='apply_fix'),
    path('data-janitor/download-cleaned/<str:job_id>/', views.download_cleaned_data, name='download_cleaned'),
    path('data-janitor/download-script/<str:job_id>/', views.download_cleaning_script, name='download_script'),
    path('feature-suggester/', views.feature_suggester_home, name='feature_suggester_home'),
    path('feature-suggester/generate/', views.generate_features, name='generate_features'),
    path('ml-debugger/', views.ml_debugger_home, name='ml_debugger_home'),
    path('ml-debugger/debug/', views.debug_ml_model, name='debug_ml_model'),
    path('sql-translator/', views.sql_translator_home, name='sql_translator_home'),
    path('sql-translator/translate/', views.translate_sql_query, name='translate_sql_query'),
    path('metrics-designer/', views.metrics_designer_home, name='metrics_designer_home'),
    path('metrics-designer/design/', views.design_metrics, name='design_metrics'),
]