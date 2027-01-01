"""The settings of a project type. Every screen, export and AI prompt reads these."""

from datetime import date
from decimal import Decimal
from typing import Annotated, Literal

from django.core.exceptions import ValidationError
from ninja import Schema
from pydantic import ConfigDict, Field, field_validator, model_validator

Text = Annotated[str, Field(min_length=1)]
# As long as the database columns for a rating, a severity and a round.
Level = Annotated[str, Field(min_length=1, max_length=50)]
Round = Annotated[str, Field(min_length=1, max_length=100)]


class Label(Schema):
    model_config = ConfigDict(str_strip_whitespace=True)

    one: str = Field(min_length=1)
    many: str = Field(min_length=1)


DEFAULT_LABELS = {
    "project": {"one": "Project", "many": "Projects"},
    "objective": {"one": "Objective", "many": "Objectives"},
    "risk": {"one": "Risk", "many": "Risks"},
    "control": {"one": "Control", "many": "Controls"},
    "test": {"one": "Control test", "many": "Control tests"},
    "sample": {"one": "Sample", "many": "Samples"},
    "issue": {"one": "Issue", "many": "Issues"},
    "action": {"one": "Action", "many": "Actions"},
}


class CustomField(Schema):
    model_config = ConfigDict(str_strip_whitespace=True)

    key: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    label: str = Field(min_length=1)
    type: Literal["text", "number", "date", "choice"]
    applies_to: Literal["project", "risk", "control", "issue"]
    required: bool = False
    options: list[Text] = []

    @model_validator(mode="after")
    def choices_need_options(self):
        if self.type == "choice" and not self.options:
            raise ValueError("A choice field needs options")
        return self

    def accepts(self, value):
        if self.type == "number":
            return isinstance(value, int | float) and not isinstance(value, bool)
        if self.type == "choice":
            return value in self.options
        if self.type == "date":
            try:
                date.fromisoformat(value)
            except (TypeError, ValueError):
                return False
        return isinstance(value, str)


class ProjectSettings(Schema):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    labels: dict[str, Label] = Field(default=DEFAULT_LABELS, validate_default=True)
    # Both scales go from lowest to highest.
    risk_ratings: list[Level] = Field(["Low", "Medium", "High", "Critical"], min_length=2)
    severities: list[Level] = Field(["Low", "Medium", "High", "Critical"], min_length=2)
    rounds: list[Round] = Field(["Initial testing", "Follow-up testing"], min_length=1)
    custom_fields: list[CustomField] = []
    # Settings for the CSV checks
    split_limit: Decimal = Field(Decimal("50000"), gt=0)
    split_window_days: int = Field(7, ge=0)
    leaver_grace_days: int = Field(0, ge=0)

    @field_validator("labels")
    @classmethod
    def fill_missing_labels(cls, labels):
        unknown = set(labels) - set(DEFAULT_LABELS)
        if unknown:
            raise ValueError(f"Unknown labels: {', '.join(sorted(unknown))}")
        return {key: labels.get(key) or Label(**DEFAULT_LABELS[key]) for key in DEFAULT_LABELS}

    @field_validator("risk_ratings", "severities", "rounds")
    @classmethod
    def no_repeats(cls, values):
        if len(set(values)) != len(values) or not all(v.strip() for v in values):
            raise ValueError("Values must be different and not empty")
        return values

    @field_validator("custom_fields")
    @classmethod
    def unique_keys(cls, fields):
        keys = [(f.applies_to, f.key) for f in fields]
        if len(set(keys)) != len(keys):
            raise ValueError("Two custom fields have the same key")
        return fields


def check_choice(name, value, allowed):
    if value not in allowed:
        raise ValidationError({name: f"Choose one of: {', '.join(allowed)}"})


def check_custom(settings, applies_to, values):
    """Check a record's custom values against the custom fields in the settings."""
    fields = {f.key: f for f in settings.custom_fields if f.applies_to == applies_to}
    errors = [f"{key} is not a custom field" for key in values if key not in fields]
    for key, field in fields.items():
        value = values.get(key)
        if value in (None, ""):
            if field.required:
                errors.append(f"{field.label} is required")
        elif not field.accepts(value):
            errors.append(f"{field.label} is not a valid {field.type}")
    if errors:
        raise ValidationError({"custom": errors})
