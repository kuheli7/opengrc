from django.apps import AppConfig


class AiConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "ai"

    def ready(self):  # runs when Django starts
        from ai import (  # noqa: F401
            action_checker,
            evidence_checker,
            issue_writer,
            report_summary,
            risk_control_drafter,
            test_step_drafter,
        )
