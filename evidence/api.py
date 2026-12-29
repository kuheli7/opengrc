from datetime import date
from pathlib import Path
from typing import Literal

from django.core.exceptions import ValidationError
from django.http import FileResponse
from ninja import File, Form, Router, Schema, Status
from ninja.files import UploadedFile

from accounts.services import create, delete, find, update, visible

from .models import Evidence, Flag
from .services import run_checks

router = Router(tags=["evidence"])
MAX_SIZE = 5 * 1024 * 1024


class EvidenceOut(Schema):
    id: int
    test_id: int
    sample_id: int | None
    title: str
    sha256: str


def check_size(file):
    if file.size > MAX_SIZE:
        raise ValidationError({"file": "The file is larger than 5 MB"})


@router.get("/evidence", response=list[EvidenceOut])
def list_evidence(request, test: int | None = None, project: int | None = None):
    rows = visible(request.user, Evidence)
    if project is not None:
        rows = rows.filter(test__control__project=project)
    return rows.filter(test=test) if test is not None else rows


@router.post("/evidence", response={201: EvidenceOut})
def upload(
    request,
    test_id: Form[int],
    title: Form[str],
    file: File[UploadedFile],
    sample_id: Form[int | None] = None,
):
    check_size(file)
    values = {"test_id": test_id, "sample_id": sample_id, "title": title, "file": file}
    return Status(201, create(request.user, Evidence, **values))


@router.post("/evidence/{int:pk}/file", response=EvidenceOut)
def replace_file(request, pk: int, file: File[UploadedFile]):
    check_size(file)
    return update(request.user, Evidence, pk, file=file)


@router.get("/evidence/{int:pk}/file")
def download(request, pk: int):
    evidence = find(request.user, Evidence, pk)
    name = Path(evidence.file.name).name
    return FileResponse(evidence.file.open("rb"), as_attachment=True, filename=name)


@router.delete("/evidence/{int:pk}", response={204: None})
def remove(request, pk: int):
    delete(request.user, Evidence, pk)
    return Status(204, None)


class FlagOut(Schema):
    id: int
    test_id: int
    check_name: str
    records: list[str]
    reason: str
    status: str
    rejection_reason: str
    check_date: date | None


class BadRow(Schema):
    file: str
    line: int
    reason: str


class RunOut(Schema):
    flags: list[FlagOut]
    bad_rows: list[BadRow]


class ReviewIn(Schema):
    status: Literal["confirmed", "rejected"]
    reason: str = ""


@router.post("/tests/{int:pk}/checks", response={201: RunOut})
def run(
    request,
    pk: int,
    payments: File[UploadedFile] = None,
    vendors: File[UploadedFile] = None,
    employees: File[UploadedFile] = None,
    accounts: File[UploadedFile] = None,
):
    files = {"payments": payments, "vendors": vendors, "employees": employees, "accounts": accounts}
    files = {kind: file for kind, file in files.items() if file}
    for file in files.values():
        check_size(file)
    flags, bad_rows = run_checks(request.user, pk, files)
    return Status(201, {"flags": flags, "bad_rows": bad_rows})


@router.get("/flags", response=list[FlagOut])
def list_flags(request, test: int | None = None, project: int | None = None):
    rows = visible(request.user, Flag)
    if project is not None:
        rows = rows.filter(test__control__project=project)
    return rows.filter(test=test) if test is not None else rows


@router.post("/flags/{int:pk}/review", response=FlagOut)
def review(request, pk: int, data: ReviewIn):
    reason = data.reason if data.status == "rejected" else ""
    return update(request.user, Flag, pk, status=data.status, rejection_reason=reason)
