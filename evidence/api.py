from pathlib import Path

from django.core.exceptions import ValidationError
from django.http import FileResponse
from ninja import File, Form, Router, Schema, Status
from ninja.files import UploadedFile

from accounts.services import create, delete, find, update, visible

from .models import Evidence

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
def list_evidence(request, test: int | None = None):
    rows = visible(request.user, Evidence)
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
