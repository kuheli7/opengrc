"use client";

import Link from "next/link";

import { useApi } from "../lib/useApi";
import { usePeople } from "../lib/usePeople";
import Loaded from "./Loaded";
import { useProject } from "./Session";

const LETTERS = { controltest: "T", test: "T", issue: "I", action: "A" };
const CODES = ["status", "result", "check_name"];
const PEOPLE = ["owner", "tester", "submitted_by", "signed_by", "invalidated_by"];

/** Who changed what, newest first.
 *
 * <HistoryList path="/history?model=issue&object_id=3" />
 */
export default function HistoryList({ path }) {
  const { nameOf } = usePeople();
  const kindOf = useKinds();
  const result = useApi(path);

  return (
    <Loaded result={result} empty="Nothing has changed yet.">
      {(entries) => (
        <>
          <ul>
            {entries.map((entry) => (
              <li key={entry.id} className="border-b border-[var(--border)] py-4 last:border-none">
                <p className="[overflow-wrap:anywhere]">
                  <strong>{nameOf(entry.user.id)}</strong>{" "}
                  <Event entry={entry} entries={entries} kindOf={kindOf} />
                </p>
                <p className="text-sm text-[var(--text-muted)]">{when(entry.created_at)}</p>
                <Changes changes={entry.changes} nameOf={nameOf} />
              </li>
            ))}
          </ul>
          {entries.length === 200 && <p>Only the last 200 changes are shown.</p>}
        </>
      )}
    </Loaded>
  );
}

/** Gives the project's own word for each kind of record. */
export function useKinds() {
  const { label } = useProject();
  const other = { signoff: "Sign-off", evidence: "Evidence", flag: "Flag" };
  return (model) => other[model] ?? label(model === "controltest" ? "test" : model);
}

/** What happened, such as "edited issue I1 Late payments". */
function Event({ entry, entries, kindOf }) {
  const kind = kindOf(entry.model).toLowerCase();
  if (entry.model === "signoff") {
    // Say which test it was. Only the entry of the signing has it.
    const signing = entries.find(
      (e) => e.model === "signoff" && e.object_id === entry.object_id && e.changes.test_id
    );
    if (signing) {
      const test = `${kindOf("test").toLowerCase()} T${signing.changes.test_id[1]}`;
      return entry.event === "invalidated"
        ? `cancelled the sign-off of ${test}`
        : `${entry.event} ${test}`;
    }
  }
  return (
    <>
      {entry.event} {kind} <Name entry={entry} entries={entries} />
    </>
  );
}

/** The reference and title. The history has no titles, so look for the last change of the title. */
function Name({ entry, entries }) {
  const { model, object_id: id } = entry;
  const same = entries.filter((e) => e.model === model && e.object_id === id);
  const titles = same.map(({ changes: c }) => (c.title ?? c.name ?? c.reference)?.[1]);
  const text = `${LETTERS[model] ?? ""}${id} ${titles.find(Boolean) ?? ""}`;
  if (model !== "issue") return text;
  return (
    <Link href={`/issues/${id}`} className="text-link">
      {text}
    </Link>
  );
}

function Changes({ changes, nameOf }) {
  const lines = Object.entries(changes).map(([field, [before, after]]) => {
    const name = field.replace(/_id$/, "");
    const show = (value) => {
      if (value === null || value === "") return "empty";
      if (typeof value === "object" && Object.keys(value).length === 0) return "empty";
      if (PEOPLE.includes(name)) return nameOf(value);
      if (LETTERS[name]) return `${LETTERS[name]}${value}`;
      if (field.endsWith("_at")) return when(value);
      if (Array.isArray(value)) return value.join(", ");
      if (typeof value === "object") {
        return Object.entries(value).map(([key, v]) => `${key}: ${v ?? "empty"}`).join(", ");
      }
      if (typeof value === "boolean") return value ? "yes" : "no";
      // "not concluded" is easier to read than "not_concluded".
      if (CODES.includes(name)) return value.replaceAll("_", " ");
      return String(value);
    };
    return { name: name.replaceAll("_", " "), before: show(before), after: show(after) };
  });

  if (lines.length === 0) return null;
  return (
    <details className="mt-2 text-sm">
      <summary className="cursor-pointer text-[var(--accent)]">
        {lines.length === 1 ? "1 change" : `${lines.length} changes`}
      </summary>
      <dl className="mt-2 grid gap-1 border-l-2 border-[var(--border)] pl-4">
        {lines.map(({ name, before, after }) => (
          <div key={name}>
            <dt className="inline text-[var(--text-muted)] first-letter:uppercase">{name}: </dt>
            <dd className="inline whitespace-pre-line [overflow-wrap:anywhere]">
              {before !== "empty" && `${before} → `}
              {after}
            </dd>
          </div>
        ))}
      </dl>
    </details>
  );
}

function when(date) {
  return new Date(date).toLocaleString("en-GB", { dateStyle: "medium", timeStyle: "short" });
}
