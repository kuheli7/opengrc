"use client";

import { useState } from "react";

import DashboardLayout from "../../components/DashboardLayout";
import Loaded from "../../components/Loaded";
import NoProject from "../../components/NoProject";
import { useProject, useUser } from "../../components/Session";
import { api } from "../../lib/api";
import { useApi } from "../../lib/useApi";
import { useTests } from "./useTests";

export default function EvidencePage() {
  const { can } = useUser();
  const { project, label, inProject } = useProject();
  const evidence = useApi(inProject("/evidence"));
  const tests = useTests();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const testName = (id) => tests.find((t) => t.id === id)?.name ?? `#${id}`;

  async function send(path, options) {
    setBusy(true);
    setError("");
    try {
      await api(path, options);
      evidence.reload();
      return true;
    } catch (problem) {
      setError(problem.message);
      return false;
    } finally {
      setBusy(false);
    }
  }

  async function upload(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const saved = await send("/evidence", { method: "POST", body: new FormData(form) });
    if (saved) form.reset();
  }

  function replace(id, file) {
    if (!file) return;
    const body = new FormData();
    body.append("file", file);
    send(`/evidence/${id}/file`, { method: "POST", body });
  }

  function remove(row) {
    if (window.confirm(`Remove "${row.title}"?`)) {
      send(`/evidence/${row.id}`, { method: "DELETE" });
    }
  }

  return (
    <DashboardLayout>
      <div className="dashboard-header">
        <div>
          <p className="eyebrow">REVIEW &amp; ACTIONS</p>
          <h1 className="page-heading">Evidence</h1>
          <p className="page-subtitle">Proof for each {label("test").toLowerCase()}.</p>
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

          {can("create", "evidence") && (
            <section className="dashboard-card mb-6">
              <div className="section-heading">
                <h2>Upload evidence</h2>
              </div>

              <form onSubmit={upload} className="flex flex-wrap items-end gap-4">
                <label className="flex flex-col gap-1">
                  Title
                  <input name="title" required maxLength={200} className="rounded border p-2" />
                </label>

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

                <label className="flex flex-col gap-1">
                  File (up to 5 MB)
                  <input name="file" type="file" required className="rounded border p-2" />
                </label>

                <button type="submit" disabled={busy} className="primary-button">
                  {busy ? "Saving…" : "Upload"}
                </button>
              </form>
            </section>
          )}

          <section className="dashboard-card">
            <Loaded result={evidence} empty="No evidence yet.">
              {(rows) => (
                <div className="table-wrapper">
                  <table className="projects-table">
                    <thead>
                      <tr>
                        <th>TITLE</th>
                        <th>{label("test").toUpperCase()}</th>
                        <th>ACTION</th>
                      </tr>
                    </thead>
                    <tbody>
                      {rows.map((row) => (
                        <tr key={row.id}>
                          <td className="project-name">{row.title}</td>
                          <td>{testName(row.test_id)}</td>
                          <td>
                            <div className="flex flex-wrap items-center gap-3">
                              <a className="text-link" href={`/api/evidence/${row.id}/file`}>
                                Download
                              </a>
                              {can("edit", "evidence") && (
                                <label className="text-link cursor-pointer">
                                  Replace
                                  <input
                                    type="file"
                                    className="sr-only"
                                    disabled={busy}
                                    onChange={(event) => replace(row.id, event.target.files[0])}
                                  />
                                </label>
                              )}
                              {can("delete", "evidence") && (
                                <button
                                  type="button"
                                  className="text-link"
                                  disabled={busy}
                                  onClick={() => remove(row)}
                                >
                                  Remove
                                </button>
                              )}
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </Loaded>
          </section>
        </>
      )}
    </DashboardLayout>
  );
}