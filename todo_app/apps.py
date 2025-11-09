from django.apps import AppConfig


class TodoAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'todo_app'
    verbose_name = 'Todo Task Manager'
    
    def ready(self):
        # Import signal handlers
        import todo_app.signals