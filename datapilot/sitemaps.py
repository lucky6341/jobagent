from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from .models import DataCleaningJob


class DataPilotSitemap(Sitemap):
    """Sitemap for DataPilot tools and public content"""
    
    changefreq = "weekly"
    priority = 0.8
    
    def items(self):
        """Return static pages and public jobs"""
        static_pages = [
            'datapilot:index',
            'datapilot:data_janitor_home',
            'datapilot:feature_suggester_home',
            'datapilot:ml_debugger_home',
            'datapilot:sql_translator_home',
            'datapilot:metrics_designer_home',
        ]
        
        # Add public jobs
        public_jobs = DataCleaningJob.objects.filter(is_public=True, status='completed')
        
        return static_pages + list(public_jobs)
    
    def location(self, item):
        if isinstance(item, str):
            return reverse(item)
        else:
            return item.get_absolute_url()
    
    def lastmod(self, item):
        if hasattr(item, 'updated_at'):
            return item.updated_at
        return None


class DataPilotJobsSitemap(Sitemap):
    """Sitemap specifically for public DataPilot jobs"""
    
    changefreq = "monthly"
    priority = 0.6
    
    def items(self):
        return DataCleaningJob.objects.filter(
            is_public=True, 
            status='completed'
        ).order_by('-created_at')
    
    def lastmod(self, obj):
        return obj.updated_at
    
    def location(self, obj):
        return obj.get_absolute_url()