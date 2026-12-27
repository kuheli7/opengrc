"use client";

import { useApi } from "../lib/useApi";
import { useProject } from "./Session";

/** How far the audit is: tests finished and signed off, issues closed, actions done. */
export default function AuditProgress() {
  const { project, label, inProject } = useProject();
  const tests = useApi(inProject("/tests"));
  const signOffs = useApi(inProject("/sign-offs"));
  const issues = useApi(inProject("/issues"));
  const actions = useApi(inProject("/actions"));

  if (!project) return null;

  const all = [tests, signOffs, issues, actions];
  const error = all.find((result) => result.error)?.error;
  if (error) return <p role="alert">{error.message}</p>;
  if (all.some((result) => result.loading)) return <p>Loading…</p>;

  const count = (rows, matches) => rows.filter(matches).length;
  const lines = [
    [
      `${label("test", "many")} finished`,
      count(tests.data, (test) => test.result !== "not_concluded"),
      tests.data.length,
    ],
    [
      `${label("test", "many")} signed off`,
      count(signOffs.data, (signOff) => !signOff.invalidated_at),
      tests.data.length,
    ],
    [
      `${label("issue", "many")} closed`,
      count(issues.data, (issue) => issue.status === "closed"),
      issues.data.length,
    ],
    [
      `${label("action", "many")} done`,
      count(actions.data, (action) => action.status === "done"),
      actions.data.length,
    ],
  ];

  return (
    <ul className="grid gap-4 sm:grid-cols-2">
      {lines.map(([text, done, total]) => (
        <li key={text}>
          <p className="mb-2 flex justify-between gap-3 text-sm">
            <span className="text-[var(--text-secondary)]">{text}</span>
            <strong>{total ? `${done} of ${total}` : "None yet"}</strong>
          </p>
          <div className="risk-track">
            <div
              className="progress-fill"
              style={{ width: `${total ? (100 * done) / total : 0}%` }}
            ></div>
          </div>
        </li>
      ))}
    </ul>
  );
}
