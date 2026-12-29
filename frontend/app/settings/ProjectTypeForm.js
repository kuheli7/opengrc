"use client";

import { useState } from "react";

import { api } from "../../lib/api";

const DEFAULT_LABELS = {
  project: { one: "Project", many: "Projects" },
  objective: { one: "Objective", many: "Objectives" },
  risk: { one: "Risk", many: "Risks" },
  control: { one: "Control", many: "Controls" },
  test: { one: "Control test", many: "Control tests" },
  sample: { one: "Sample", many: "Samples" },
  issue: { one: "Issue", many: "Issues" },
  action: { one: "Action", many: "Actions" },
};

const DEFAULT_SETTINGS = {
  labels: DEFAULT_LABELS,
  risk_ratings: ["Low", "Medium", "High", "Critical"],
  severities: ["Low", "Medium", "High", "Critical"],
  rounds: ["Initial testing", "Follow-up testing"],
  custom_fields: [],
  split_limit: "50000",
  split_window_days: "7",
  leaver_grace_days: "0",
};

function getSettings(initial) {
  const settings = initial?.settings ?? {};

  return {
    ...DEFAULT_SETTINGS,
    ...settings,
    labels: Object.fromEntries(
      Object.entries(DEFAULT_LABELS).map(([key, value]) => [
        key,
        { ...value, ...settings.labels?.[key] },
      ]),
    ),
    custom_fields: settings.custom_fields ?? [],
  };
}

function ListEditor({ label, values, onChange }) {
  function update(index, value) {
    onChange(values.map((item, i) => (i === index ? value : item)));
  }

  function remove(index) {
    onChange(values.filter((_, i) => i !== index));
  }

  return (
    <div className="flex flex-col gap-2">
      <h3 className="font-medium">{label}</h3>

      {values.map((value, index) => (
        <div key={index} className="flex gap-2">
          <input
            className="w-full rounded-md border border-[var(--border)] bg-[var(--bg-main)] p-2.5"
            value={value}
            onChange={(event) => update(index, event.target.value)}
          />

          <button
            type="button"
            className="text-link"
            onClick={() => remove(index)}
          >
            Remove
          </button>
        </div>
      ))}

      <button
        type="button"
        className="text-link self-start"
        onClick={() => onChange([...values, ""])}
      >
        + Add value
      </button>
    </div>
  );
}

export default function ProjectTypeForm({ initial, onSaved, onCancel }) {
  const [name, setName] = useState(initial?.name ?? "");
  const [settings, setSettings] = useState(() => getSettings(initial));
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  function updateSetting(key, value) {
    setSettings((current) => ({ ...current, [key]: value }));
  }

  function updateLabel(key, field, value) {
    setSettings((current) => ({
      ...current,
      labels: {
        ...current.labels,
        [key]: {
          ...current.labels[key],
          [field]: value,
        },
      },
    }));
  }

  function updateCustomField(index, field, value) {
    const updated = settings.custom_fields.map((item, i) =>
      i === index ? { ...item, [field]: value } : item,
    );

    updateSetting("custom_fields", updated);
  }

  function addCustomField() {
    updateSetting("custom_fields", [
      ...settings.custom_fields,
      {
        key: "",
        label: "",
        type: "text",
        applies_to: "project",
        required: false,
        options: [],
      },
    ]);
  }

  function removeCustomField(index) {
    updateSetting(
      "custom_fields",
      settings.custom_fields.filter((_, i) => i !== index),
    );
  }

  async function save(event) {
    event.preventDefault();
    setBusy(true);
    setError("");

    const body = {
      name: name.trim(),
      settings: {
        ...settings,
        split_limit: Number(settings.split_limit),
        split_window_days: Number(settings.split_window_days),
        leaver_grace_days: Number(settings.leaver_grace_days),
        custom_fields: settings.custom_fields.map((field) => ({
          ...field,
          options:
            field.type === "choice" ? field.options : [],
        })),
      },
    };

    try {
      const saved = initial
        ? await api(`/project-types/${initial.id}`, {
            method: "PATCH",
            body,
          })
        : await api("/project-types", {
            method: "POST",
            body,
          });

      onSaved(saved);
    } catch (problem) {
      setError(problem.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={save} className="flex flex-col gap-6">
      <section className="flex flex-col gap-3">
        <h2 className="text-lg font-semibold">Project Type</h2>

        <label className="flex flex-col gap-1.5">
          Project type name
          <input
            required
            maxLength={200}
            value={name}
            onChange={(event) => setName(event.target.value)}
            className="w-full rounded-md border border-[var(--border)] bg-[var(--bg-main)] p-2.5"
          />
        </label>
      </section>

      <section className="dashboard-card flex flex-col gap-4">
        <h2 className="text-lg font-semibold">Labels</h2>
        <p className="text-sm text-[var(--text-muted)]">
          Choose the singular and plural names used throughout this project type.
        </p>

        <div className="grid gap-4 sm:grid-cols-2">
          {Object.entries(settings.labels).map(([key, label]) => (
            <div key={key} className="flex flex-col gap-2">
              <h3 className="font-medium capitalize">
                {key.replaceAll("_", " ")}
              </h3>

              <input
                aria-label={`${key} singular label`}
                value={label.one}
                onChange={(event) =>
                  updateLabel(key, "one", event.target.value)
                }
                placeholder="Singular"
                required
                className="rounded-md border border-[var(--border)] bg-[var(--bg-main)] p-2.5"
              />

              <input
                aria-label={`${key} plural label`}
                value={label.many}
                onChange={(event) =>
                  updateLabel(key, "many", event.target.value)
                }
                placeholder="Plural"
                required
                className="rounded-md border border-[var(--border)] bg-[var(--bg-main)] p-2.5"
              />
            </div>
          ))}
        </div>
      </section>

      <section className="dashboard-card flex flex-col gap-5">
        <h2 className="text-lg font-semibold">
          Rating Scales & Testing Rounds
        </h2>

        <ListEditor
          label="Risk ratings (lowest to highest)"
          values={settings.risk_ratings}
          onChange={(value) => updateSetting("risk_ratings", value)}
        />

        <ListEditor
          label="Severities (lowest to highest)"
          values={settings.severities}
          onChange={(value) => updateSetting("severities", value)}
        />

        <ListEditor
          label="Testing rounds"
          values={settings.rounds}
          onChange={(value) => updateSetting("rounds", value)}
        />
      </section>

      <section className="dashboard-card flex flex-col gap-4">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold">Custom Fields</h2>

          <button
            type="button"
            className="text-link"
            onClick={addCustomField}
          >
            + Add Field
          </button>
        </div>

        {settings.custom_fields.length === 0 && (
          <p className="text-sm text-[var(--text-muted)]">
            No custom fields added.
          </p>
        )}

        {settings.custom_fields.map((field, index) => (
          <div
            key={index}
            className="flex flex-col gap-3 rounded-lg border border-[var(--border)] p-4"
          >
            <div className="flex justify-between">
              <h3 className="font-medium">Custom Field {index + 1}</h3>

              <button
                type="button"
                className="text-link"
                onClick={() => removeCustomField(index)}
              >
                Remove
              </button>
            </div>

            <label className="flex flex-col gap-1">
              Field key
              <input
                required
                value={field.key}
                onChange={(event) =>
                  updateCustomField(index, "key", event.target.value)
                }
                placeholder="e.g. department"
                className="rounded-md border border-[var(--border)] bg-[var(--bg-main)] p-2.5"
              />
            </label>

            <label className="flex flex-col gap-1">
              Display label
              <input
                required
                value={field.label}
                onChange={(event) =>
                  updateCustomField(index, "label", event.target.value)
                }
                placeholder="e.g. Department"
                className="rounded-md border border-[var(--border)] bg-[var(--bg-main)] p-2.5"
              />
            </label>

            <div className="grid gap-3 sm:grid-cols-2">
              <label className="flex flex-col gap-1">
                Field type
                <select
                  value={field.type}
                  onChange={(event) =>
                    updateCustomField(index, "type", event.target.value)
                  }
                  className="rounded-md border border-[var(--border)] bg-[var(--bg-main)] p-2.5"
                >
                  {["text", "number", "date", "choice"].map((type) => (
                    <option key={type} value={type}>
                      {type}
                    </option>
                  ))}
                </select>
              </label>

              <label className="flex flex-col gap-1">
                Applies to
                <select
                  value={field.applies_to}
                  onChange={(event) =>
                    updateCustomField(index, "applies_to", event.target.value)
                  }
                  className="rounded-md border border-[var(--border)] bg-[var(--bg-main)] p-2.5"
                >
                  {["project", "risk", "control", "issue"].map((kind) => (
                    <option key={kind} value={kind}>
                      {kind}
                    </option>
                  ))}
                </select>
              </label>
            </div>

            {field.type === "choice" && (
              <label className="flex flex-col gap-1">
                Options (comma-separated)
                <input
                  required
                  value={field.options.join(", ")}
                  onChange={(event) =>
                    updateCustomField(
                      index,
                      "options",
                      event.target.value
                        .split(",")
                        .map((item) => item.trim())
                        .filter(Boolean),
                    )
                  }
                  placeholder="Yes, No, Not applicable"
                  className="rounded-md border border-[var(--border)] bg-[var(--bg-main)] p-2.5"
                />
              </label>
            )}

            <label className="flex items-center gap-2">
              <input
                type="checkbox"
                checked={field.required}
                onChange={(event) =>
                  updateCustomField(index, "required", event.target.checked)
                }
              />
              Required field
            </label>
          </div>
        ))}
      </section>

      <section className="dashboard-card flex flex-col gap-4">
        <h2 className="text-lg font-semibold">CSV Check Limits</h2>

        <label className="flex flex-col gap-1.5">
          Split limit
          <input
            type="number"
            min="0.01"
            step="any"
            required
            value={settings.split_limit}
            onChange={(event) =>
              updateSetting("split_limit", event.target.value)
            }
            className="rounded-md border border-[var(--border)] bg-[var(--bg-main)] p-2.5"
          />
        </label>

        <label className="flex flex-col gap-1.5">
          Split window (days)
          <input
            type="number"
            min="0"
            step="1"
            required
            value={settings.split_window_days}
            onChange={(event) =>
              updateSetting("split_window_days", event.target.value)
            }
            className="rounded-md border border-[var(--border)] bg-[var(--bg-main)] p-2.5"
          />
        </label>

        <label className="flex flex-col gap-1.5">
          Leaver grace period (days)
          <input
            type="number"
            min="0"
            step="1"
            required
            value={settings.leaver_grace_days}
            onChange={(event) =>
              updateSetting("leaver_grace_days", event.target.value)
            }
            className="rounded-md border border-[var(--border)] bg-[var(--bg-main)] p-2.5"
          />
        </label>
      </section>

      {error && (
        <p role="alert" className="text-[var(--high)]">
          {error}
        </p>
      )}

      <div className="flex items-center gap-4">
        <button className="primary-button" disabled={busy}>
          {busy ? "Saving..." : initial ? "Save Changes" : "Create Project Type"}
        </button>

        {onCancel && (
          <button
            type="button"
            className="text-link"
            onClick={onCancel}
          >
            Cancel
          </button>
        )}
      </div>
    </form>
  );
}