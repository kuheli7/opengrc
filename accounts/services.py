"""The service layer. Every read and write of audit data goes through here.

It checks the role (403), checks the organization (404), and records history.
"""

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import ProtectedError
from django.db.models.fields.files import FieldFile
from django.http import Http404
from django.shortcuts import get_object_or_404

from .models import HistoryEntry
from .permissions import records_for, require


def visible(user, model):
    """The records of this type that the user may see."""
    require(user, "view", model)
    return records_for(user, model)


def find(user, model, pk):
    return get_object_or_404(visible(user, model), pk=pk)


def locked(user, model, pk, permission="edit"):
    """Get a record to change it. Nobody else can change it until we finish."""
    require(user, permission, model)
    return get_object_or_404(records_for(user, model).select_for_update(), pk=pk)


@transaction.atomic
def create(user, model, **values):
    require(user, "create", model)
    return save(user, model(organization_id=user.organization_id), "created", **values)


@transaction.atomic
def update(user, model, pk, **values):
    return save(user, locked(user, model, pk), "edited", **values)


@transaction.atomic
def delete(user, model, pk):
    obj = locked(user, model, pk, "delete")
    _add_history(user, obj, "deleted", {})
    obj.after_change(user, f"{obj._meta.verbose_name} deleted")
    try:
        obj.delete()
    except ProtectedError as exc:
        raise ValidationError("Other records still use this") from exc


def save(user, obj, event, **values):
    """Check the values, save them and add a history entry. Call create or update instead,
    unless you already have the record from locked()."""
    old, links = {}, {}
    for name, value in values.items():
        field = obj._meta.get_field(name)
        if isinstance(value, str):
            value = value.strip()  # so a title of only spaces counts as empty
        if value is None and not field.null:
            raise ValidationError({name: "This cannot be empty"})
        if field.many_to_many:
            links[name] = _same_organization(user, field.related_model, value)
            old[name] = sorted(r.pk for r in getattr(obj, name).all()) if obj.pk else []
            continue
        old[name] = history_value(getattr(obj, field.attname))
        if field.is_relation and value is not None:
            _same_organization(user, field.related_model, [value])
        if obj.pk and field.name in getattr(obj, "FIXED", ()) and value != old[name]:
            raise ValidationError({name: "This cannot be changed later"})
        setattr(obj, field.attname, value)

    obj.full_clean()
    for name, records in links.items():
        if any(r.project.pk != obj.project.pk for r in records):
            raise ValidationError({name: "These belong to another project"})
    obj.save()
    for name, records in links.items():
        getattr(obj, name).set(records)

    new = {
        n: sorted(r.pk for r in links[n]) if n in links else history_value(getattr(obj, n))
        for n in values
    }
    changes = {n: [old[n], new[n]] for n in values if old[n] != new[n]}
    _add_history(user, obj, event, changes)
    if changes:
        obj.after_change(user, f"{obj._meta.verbose_name} {event}: {', '.join(changes)}")
    return obj


def history_value(value):
    """The history keeps the name of a file, not the file."""
    return value.name if isinstance(value, FieldFile) else value


def _add_history(user, obj, event, changes):
    project = getattr(obj, "project", None)
    HistoryEntry.objects.create(
        organization_id=user.organization_id,
        user=user,
        event=event,
        model=obj._meta.model_name,
        object_id=obj.pk,
        project_id=project.pk if project else None,
        changes=changes,
    )


def _same_organization(user, model, ids):
    """Linking to another organization's record gives "not found", like reading it does."""
    records = list(model.objects.filter(organization_id=user.organization_id, pk__in=ids))
    if len(records) != len(set(ids)):
        raise Http404("Not found")
    return records
