"use client";

import { useState } from "react";

import DashboardLayout from "../../components/DashboardLayout";
import Loaded from "../../components/Loaded";
import NoProject from "../../components/NoProject";
import { useProject, useUser } from "../../components/Session";
import { api } from "../../lib/api";
import { useApi } from "../../lib/useApi";
import AiCheck from "./AiCheck";
import { useTests } from "./useTests";

export default function EvidencePage() {
  const { can } = useUser();
  const { project, label, inProject } = useProject();
  const evidence = useApi(inProject("/evidence"));
  const tests = useTests();
  const { data: allTests = [] } = useApi(inProject("/tests"));
  const { data: samples = [] } = useApi(inProject("/samples"));
  const [testId, setTestId] = useState("");
  const [checking, setChecking] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const testName = (id) => tests.find((t) => t.id === id)?.name ?? `#${id}`;

  const chosenTest = Number(testId || tests[0]?.id);
  const sampleOf = (id) => samples.find((s) => s.id === id);
  const canCheck = (row) =>
    sampleOf(row.sample_id) && allTests.find((t) => t.id === row.test_id)?.attributes.length > 0;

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
    const body = new FormData(form);
    if (!body.get("sample_id")) body.delete("sample_id");
    const saved = await send("/evidence", { method: "POST", body });
    if (saved) {
      form.reset();
      setTestId("");
    }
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
                  <select
                    name="test_id"
                    required
                    onChange={(event) => setTestId(event.target.value)}
                    className="rounded border p-2 bg-[var(--bg-card)]"
                  >
                    {tests.map((t) => (
                      <option key={t.id} value={t.id}>
                        {t.name}
                      </option>
                    ))}
                  </select>
                </label>

                <label className="flex flex-col gap-1">
                  Sample (optional)
                  <select name="sample_id" className="rounded border p-2 bg-[var(--bg-card)]">
                    <option value="">No sample</option>
                    {samples
                      .filter((s) => s.test_id === chosenTest)
                      .map((s) => (
                        <option key={s.id} value={s.id}>
                          {s.reference}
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

          {checking && (
            <AiCheck
              key={checking.sample.id}
              {...checking}
              onClose={() => setChecking(null)}
            />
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
                        <th>SAMPLE</th>
                        <th>ACTION</th>
                      </tr>
                    </thead>
                    <tbody>
                      {rows.map((row) => (
                        <tr key={row.id}>
                          <td className="project-name">{row.title}</td>
                          <td>{testName(row.test_id)}</td>
                          <td>{sampleOf(row.sample_id)?.reference ?? "-"}</td>
                          <td>
                            <div className="flex flex-wrap items-center gap-3">
                              <a className="text-link" href={`/api/evidence/${row.id}/file`}>
                                Download
                              </a>
                              {can("edit", "evidence") && (
                                <label className="text-link relative cursor-pointer">
                                  Replace
                                  <input
                                    type="file"
                                    className="sr-only"
                                    disabled={busy}
                                    onChange={(event) => replace(row.id, event.target.files[0])}
                                  />
                                </label>
                              )}
                              {can("create", "evidence") && canCheck(row) && (
                                <button
                                  type="button"
                                  className="text-link"
                                  onClick={() =>
                                    setChecking({
                                      sample: sampleOf(row.sample_id),
                                      test: allTests.find((t) => t.id === row.test_id),
                                      files: rows.filter((r) => r.sample_id === row.sample_id),
                                    })
                                  }
                                >
                                  Check with AI
                                </button>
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