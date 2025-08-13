from django.apps import AppConfig


class DatapilotConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'datapilot'
    verbose_name = 'DataPilot - AI Data Tools'
    
    def ready(self):
        """Initialize app signals and configurations"""
        import datapilot.signals