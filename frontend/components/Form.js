"use client";

import { createContext, useContext, useState } from "react";

const BOX =
  "w-full rounded-md border border-[var(--border)] bg-[var(--bg-main)] p-2.5 aria-invalid:border-[var(--high)]";

const WrongFields = createContext({});

/**
 * Sends form values to save().
 * Displays backend validation errors.
 */
export function Form({ save, button = "Save", onCancel, children }) {
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  async function submit(event) {
    event.preventDefault();

    const values = readValues(event.currentTarget);

    setBusy(true);
    setError(null);

    try {
      await save(values);
    } catch (problem) {
      setError(problem);
    }

    setBusy(false);
  }

  return (
    <WrongFields.Provider value={error?.fields ?? {}}>
      <form onSubmit={submit} className="flex flex-col gap-4">
        {children}

        {error && (
          <p role="alert" className="text-[var(--high)]">
            {error.message}
          </p>
        )}

        <div className="flex items-center gap-5">
          <button className="primary-button" disabled={busy}>
            {busy ? "Saving…" : button}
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
    </WrongFields.Provider>
  );
}

function readValues(form) {
  const values = {};

  for (const box of form.elements) {
    if (!box.name) continue;

    if (box.type === "checkbox") {
      if (!box.checked) continue;

      values[box.name] ??= [];
      values[box.name].push(box.value);
      continue;
    }

    const value = readValue(box);
    const [name, key] = box.name.split(".");

    if (key) {
      values[name] = {
        ...values[name],
        [key]: value,
      };
    } else {
      values[name] = value;
    }
  }

  return values;
}

function readValue(box) {
  if (box.type === "select-multiple") {
    return Array.from(
      box.selectedOptions,
      (option) => option.value,
    );
  }

  if (box.type === "number" && box.value) {
    return box.valueAsNumber;
  }

  const canBeNull = ["date", "number", "select-one"].includes(
    box.type,
  );

  return canBeNull && !box.value ? null : box.value;
}

export function Text({ label, hint, long, ...props }) {
  const wrong = props.name in useContext(WrongFields);

  return (
    <label className="flex flex-col gap-1.5">
      <span>
        {label}
        {hint && (
          <span className="text-[var(--text-muted)]">
            : {hint}
          </span>
        )}
      </span>

      {long ? (
        <textarea
          rows={3}
          className={BOX}
          aria-invalid={wrong}
          {...props}
        />
      ) : (
        <input
          className={BOX}
          aria-invalid={wrong}
          {...props}
        />
      )}
    </label>
  );
}

export function Choice({ label, options, empty, ...props }) {
  const wrong = props.name in useContext(WrongFields);

  return (
    <label className="flex flex-col gap-1.5">
      {label}

      <select
        className={BOX}
        aria-invalid={wrong}
        {...props}
      >
        {empty && <option value="">{empty}</option>}

        {options.map(([value, text]) => (
          <option key={value} value={value}>
            {text}
          </option>
        ))}
      </select>
    </label>
  );
}

export function MultiChoice({
  label,
  options,
  selected = [],
  ...props
}) {
  const wrong = props.name in useContext(WrongFields);

  return (
    <fieldset className="flex flex-col gap-3">
      <legend className="mb-1">{label}</legend>

      {options.length === 0 ? (
        <p className="text-sm text-[var(--text-muted)]">
          No options available.
        </p>
      ) : (
        <div
          className={`flex flex-col gap-2 rounded-md border border-[var(--border)] p-3 ${
            wrong ? "border-[var(--high)]" : ""
          }`}
        >
          {options.map(([value, text]) => (
            <label
              key={value}
              className="flex cursor-pointer items-center gap-3"
            >
              <input
                type="checkbox"
                name={props.name}
                value={value}
                defaultChecked={selected.some(
                  (id) => String(id) === String(value),
                )}
                className="h-4 w-4 accent-[var(--accent)]"
              />

              <span>{text}</span>
            </label>
          ))}
        </div>
      )}

      <span className="text-sm text-[var(--text-muted)]">
        Select one or more risks to link to this control.
      </span>
    </fieldset>
  );
}

export function CustomFields({ settings, kind, values = {} }) {
  return customFields(settings, kind).map((field) => {
    const props = {
      label: field.label,
      name: `custom.${field.key}`,
      required: field.required,
      defaultValue: values[field.key] ?? "",
    };

    return field.type === "choice" ? (
      <Choice
        key={field.key}
        options={field.options.map((option) => [
          option,
          option,
        ])}
        empty="Choose"
        {...props}
      />
    ) : (
      <Text
        key={field.key}
        type={field.type}
        step="any"
        {...props}
      />
    );
  });
}

export function customFields(settings, kind) {
  return (
    settings?.custom_fields.filter(
      (field) => field.applies_to === kind,
    ) ?? []
  );
}