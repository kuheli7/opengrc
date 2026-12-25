from datetime import timedelta

from django.db import migrations
from django.utils import timezone

FUNC = "issues.reminders.send_reminders"


def add(apps, schema_editor):
    # 03:30 UTC is 9:00 in India
    tomorrow = timezone.now() + timedelta(days=1)
    first = tomorrow.replace(hour=3, minute=30, second=0, microsecond=0)
    Schedule = apps.get_model("django_q", "Schedule")
    Schedule.objects.create(
        name="Action reminders", func=FUNC, schedule_type="D", repeats=-1, next_run=first
    )


def remove(apps, schema_editor):
    apps.get_model("django_q", "Schedule").objects.filter(func=FUNC).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("issues", "0001_initial"),
        ("django_q", "0019_alter_task_options_alter_ormq_key_alter_ormq_lock_and_more"),
    ]
    operations = [migrations.RunPython(add, remove)]
