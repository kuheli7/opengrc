from django.core.management import call_command

from demo.generate import build


def test_same_seed_gives_same_data():
    assert build(42) == build(42)


def test_command_writes_files(tmp_path):
    call_command("seed_demo", seed=42, out=str(tmp_path))
    assert (tmp_path / "data" / "payments.csv").exists()
    assert (tmp_path / "answer_keys" / "checks.json").exists()
