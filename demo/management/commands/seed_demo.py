from pathlib import Path

from django.core.management.base import BaseCommand

from demo.generate import write
from demo.load import load


class Command(BaseCommand):
    help = "Build the made-up companies."

    def add_arguments(self, parser):
        parser.add_argument("--seed", type=int, default=42)
        parser.add_argument("--out", default="demo/output")

    def handle(self, *args, **options):
        write(options["seed"], options["out"])
        self.stdout.write(f"Demo files written to {options['out']}")
        if load(Path(options["out"]) / "data"):
            self.stdout.write("Both companies loaded")
        else:
            self.stdout.write("Companies already in the database, so it was not changed")
