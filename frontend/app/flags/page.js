"use client";

import { useState } from "react";

import DashboardLayout from "../../components/DashboardLayout";
import Loaded from "../../components/Loaded";
import NoProject from "../../components/NoProject";
import { useProject, useUser } from "../../components/Session";
import { api } from "../../lib/api";
import { useApi } from "../../lib/useApi";
import { useTests } from "../evidence/useTests";

const NAMES = {
  duplicate_payment: "Duplicate payment",
  unknown_vendor: "Unknown vendor",
  same_person: "Same-person entry and approval",
  paid_before_approved: "Paid before approved",
  split_purchase: "Split purchase",
  leaver_access: "Leaver with active access",
};
const FILES = ["payments", "vendors", "employees", "accounts"];

export default function FlagsPage() {
  const { can } = useUser();
  const { project, label, inProject } = useProject();
  const flags = useApi(inProject("/flags"));
  const tests = useTests();
  const [filter, setFilter] = useState("all");
  const [rejecting, setRejecting] = useState(null);
  const [error, setError] = useState("");
  const [summary, setSummary] = useState(null);
  const [busy, setBusy] = useState(false);

  async function run(event) {
    event.preventDefault();
    const body = new FormData(event.currentTarget);
    const testId = body.get("test_id");
    body.delete("test_id");
    for (const name of FILES) {
      if (!body.get(name)?.size) body.delete(name);
    }

    setBusy(true);
    setError("");
    setSummary(null);
    try {
      setSummary(await api(`/tests/${testId}/checks`, { method: "POST", body }));
      flags.reload();
    } catch (problem) {
      setError(problem.message);
    } finally {
      setBusy(false);
    }
  }

  async function review(id, status, reason = "") {
    setError("");
    try {
      await api(`/flags/${id}/review`, { method: "POST", body: { status, reason } });
      setRejecting(null);
      flags.reload();
    } catch (problem) {
      setError(problem.message);
    }
  }

  function reject(event, id) {
    event.preventDefault();
    review(id, "rejected", new FormData(event.currentTarget).get("reason").trim());
  }

  return (
    <DashboardLayout>
      <div className="dashboard-header">
        <div>
          <p className="eyebrow">REVIEW &amp; ACTIONS</p>
          <h1 className="page-heading">Flags</h1>
          <p className="page-subtitle">Confirm or reject what the CSV checks found.</p>
        </div>
      </div>

      {!project ? (
        <NoProject />
      ) : (
        <>
          {error && (
            <p role="alert" className="mb-4 text-[var(--high)]">
              {error}
            </p>
          )}

          {can("create", "flag") && (
            <section className="dashboard-card mb-6">
              <div className="section-heading">
                <h2>Run checks</h2>
              </div>
              <p className="mb-3">Upload payments, or both employees and accounts.</p>

              <form onSubmit={run} className="flex flex-wrap items-end gap-4">
                <label className="flex flex-col gap-1">
                  {label("test")}
                  <select name="test_id" required className="rounded border p-2 bg-[var(--bg-card)]">
                    {tests.map((t) => (
                      <option key={t.id} value={t.id}>
                        {t.name}
                      </option>
                    ))}
                  </select>
                </label>

                {FILES.map((name) => (
                  <label key={name} className="flex flex-col gap-1">
                    {name}.csv
                    <input name={name} type="file" accept=".csv" className="rounded border p-2" />
                  </label>
                ))}

                <button type="submit" disabled={busy} className="primary-button">
                  {busy ? "Running…" : "Run checks"}
                </button>
              </form>

              {summary && (
                <div role="status" className="mt-3">
                  <p>{summary.flags.length} new flags.</p>
                  {summary.bad_rows.map((row) => (
                    <p key={`${row.file}-${row.line}`}>
                      {row.file}.csv line {row.line}: {row.reason}
                    </p>
                  ))}
                </div>
              )}
            </section>
          )}

          <section className="dashboard-card">
            <label className="mb-3 flex w-fit flex-col gap-1">
              Show
              <select
                value={filter}
                onChange={(event) => setFilter(event.target.value)}
                className="rounded border p-2 bg-[var(--bg-card)]"
              >
                <option value="all">All</option>
                <option value="open">Open</option>
                <option value="confirmed">Confirmed</option>
                <option value="rejected">Rejected</option>
              </select>
            </label>

            <Loaded result={flags} empty="No flags yet.">
              {(rows) => {
                const shown = rows.filter((f) => filter === "all" || f.status === filter);
                if (shown.length === 0) return <p>No flags with this status.</p>;
                return (
                  <div className="table-wrapper">
                    <table className="projects-table">
                      <thead>
                        <tr>
                          <th>CHECK</th>
                          <th>RECORDS</th>
                          <th>REASON</th>
                          <th>STATUS</th>
                          <th>ACTION</th>
                        </tr>
                      </thead>
                      <tbody>
                        {shown.map((flag) => (
                          <tr key={flag.id}>
                            <td className="project-name">
                              {NAMES[flag.check_name] ?? flag.check_name}
                            </td>
                            <td>{flag.records.join(", ")}</td>
                            <td>{flag.reason}</td>
                            <td>
                              {flag.status}
                              {flag.rejection_reason && <p>Why: {flag.rejection_reason}</p>}
                            </td>
                            <td>
                              {!can("edit", "flag") ? null : rejecting === flag.id ? (
                                <form
                                  onSubmit={(event) => reject(event, flag.id)}
                                  className="flex gap-2"
                                >
                                  <input
                                    name="reason"
                                    required
                                    aria-label="Reason for rejecting"
                                    placeholder="Reason"
                                    className="rounded border p-1"
                                  />
                                  <button type="submit" className="text-link">
                                    Save
                                  </button>
                                  <button
                                    type="button"
                                    className="text-link"
                                    onClick={() => setRejecting(null)}
                                  >
                                    Cancel
                                  </button>
                                </form>
                              ) : (
                                <div className="flex gap-3">
                                  <button
                                    type="button"
                                    className="text-link"
                                    onClick={() => review(flag.id, "confirmed")}
                                  >
                                    Confirm
                                  </button>
                                  <button
                                    type="button"
                                    className="text-link"
                                    onClick={() => setRejecting(flag.id)}
                                  >
                                    Reject
                                  </button>
                                </div>
                              )}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                );
              }}
            </Loaded>
          </section>
        </>
      )}
    </DashboardLayout>
  );
}