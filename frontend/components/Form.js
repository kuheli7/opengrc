"use client";

import { createContext, useContext, useState } from "react";

const BOX =
  "w-full rounded-md border border-[var(--border)] bg-[var(--bg-main)] p-2.5 aria-invalid:border-[var(--high)]";
const WrongFields = createContext({});

/** Sends its values to save(). If Django refuses them, it shows why and marks the wrong fields.
 *
 * <Form save={(values) => api("/risks", { method: "POST", body: values })}>
 *   <Text label="Title" name="title" required />
 * </Form>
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
    <WrongFields value={error?.fields ?? {}}>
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
            <button type="button" className="text-link" onClick={onCancel}>
              Cancel
            </button>
          )}
        </div>
      </form>
    </WrongFields>
  );
}

function readValues(form) {
  const values = {};
  for (const box of form.elements) {
    if (!box.name) continue;
    const value = readValue(box);
    // "custom.cost" becomes values.custom.cost, the way Django expects it.
    const [name, key] = box.name.split(".");
    if (key) values[name] = { ...values[name], [key]: value };
    else values[name] = value;
  }
  return values;
}

function readValue(box) {
  if (box.type === "number" && box.value) return box.valueAsNumber;
  // Django wants null for a date, number or choice that is left empty.
  const canBeNull = ["date", "number", "select-one"].includes(box.type);
  return canBeNull && !box.value ? null : box.value;
}

/** One line of text, or several with `long`. Takes everything an <input> takes. */
export function Text({ label, hint, long, ...props }) {
  const wrong = props.name in useContext(WrongFields);
  return (
    <label className="flex flex-col gap-1.5">
      <span>
        {label}
        {hint && <span className="text-[var(--text-muted)]">: {hint}</span>}
      </span>
      {long ? (
        <textarea rows={3} className={BOX} aria-invalid={wrong} {...props} />
      ) : (
        <input className={BOX} aria-invalid={wrong} {...props} />
      )}
    </label>
  );
}

/** A dropdown. options is a list of [value, text]. empty is the text for choosing nothing. */
export function Choice({ label, options, empty, ...props }) {
  const wrong = props.name in useContext(WrongFields);
  return (
    <label className="flex flex-col gap-1.5">
      {label}
      <select className={BOX} aria-invalid={wrong} {...props}>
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

/** The project's custom fields for one kind of record: "project", "risk", "control" or "issue". */
export function CustomFields({ settings, kind, values = {} }) {
  return customFields(settings, kind).map((field) => {
    const props = {
      label: field.label,
      name: `custom.${field.key}`,
      required: field.required,
      defaultValue: values[field.key] ?? "",
    };
    return field.type === "choice" ? (
      <Choice key={field.key} options={field.options.map((o) => [o, o])} empty="Choose" {...props} />
    ) : (
      <Text key={field.key} type={field.type} step="any" {...props} />
    );
  });
}

export function customFields(settings, kind) {
  return settings?.custom_fields.filter((field) => field.applies_to === kind) ?? [];
}
