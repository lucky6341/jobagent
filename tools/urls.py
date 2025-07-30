from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('data-janitor/', views.data_janitor_home, name='data_janitor_home'),
    path('data-janitor/upload-analyze/', views.upload_and_analyze, name='upload_analyze'),
    path('data-janitor/clean-data/', views.clean_data, name='clean_data'),
    path('data-janitor/download-cleaned/<str:job_id>/', views.download_cleaned_data, name='download_cleaned'),
    path('data-janitor/download-script/<str:job_id>/', views.download_cleaning_script, name='download_script'),
]