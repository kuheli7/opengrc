from django.apps import AppConfig


class AiConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "ai"

    def ready(self):  # runs when Django starts
        from ai import action_checker, issue_writer, report_summary  # noqa: F401
