from django.apps import AppConfig


class TasksConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.tasks'
    
    def ready(self):
        """Start background scheduler on app startup"""
        # Import here to avoid circular imports
        from .scheduler import start_scheduler
        
        # Only start scheduler if not in migration or other management commands
        import sys
        if 'runserver' in sys.argv or 'gunicorn' in sys.argv[0]:
            try:
                start_scheduler()
                print("Background task scheduler started")
            except Exception as e:
                print(f"Warning: Could not start scheduler: {e}")
