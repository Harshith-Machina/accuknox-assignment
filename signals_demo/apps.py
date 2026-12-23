from django.apps import AppConfig


class SignalsDemoConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "signals_demo"

    def ready(self):
        # Connect the receivers in signals.py
        from . import signals  # noqa: F401
