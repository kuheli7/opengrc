from django.core.management.base import BaseCommand

from demo.generate import write


class Command(BaseCommand):
    help = "Build the made-up company data."

    def add_arguments(self, parser):
        parser.add_argument("--seed", type=int, default=42)
        parser.add_argument("--out", default="demo/output")

    def handle(self, *args, **options):
        write(options["seed"], options["out"])
        self.stdout.write(f"Demo data written to {options['out']}")
