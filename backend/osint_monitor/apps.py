from django.apps import AppConfig

class OsintMonitorConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'osint_monitor'
    
    def ready(self):
        import osint_monitor.signals  # Import signals if any