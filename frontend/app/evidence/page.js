"use client";

import { useState } from "react";

import DashboardLayout from "../../components/DashboardLayout";

const MAX_SIZE = 5 * 1024 * 1024;

const sampleRows = [
  { id: 1, title: "Payment approval log", test: "Invoice match", file: "approvals.csv" },
  { id: 2, title: "Leaver account export", test: "Access removal", file: "accounts.csv" },
];

export default function EvidencePage() {
  const [rows, setRows] = useState(sampleRows);
  const [error, setError] = useState("");

  function upload(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    const file = data.get("file");

    if (file.size > MAX_SIZE) {
      setError("The file is larger than 5 MB.");
      return;
    }

    setError("");
    setRows([
      ...rows,
      { id: Date.now(), title: data.get("title"), test: data.get("test"), file: file.name },
    ]);
    form.reset();
  }

  return (
    <DashboardLayout>
      <div className="dashboard-header">
        <div>
          <p className="eyebrow">REVIEW &amp; ACTIONS</p>
          <h1 className="page-heading">Evidence</h1>
          <p className="page-subtitle">Upload proof for a control test.</p>
        </div>
      </div>

      <section className="dashboard-card">
        <div className="section-heading">
          <h2>Upload evidence</h2>
        </div>

        <form onSubmit={upload} className="flex flex-wrap items-end gap-4">
          <label className="flex flex-col gap-1">
            Title
            <input name="title" required maxLength={200} className="rounded border p-2" />
          </label>

          <label className="flex flex-col gap-1">
            Control test
            <select name="test" className="rounded border p-2 bg-[var(--bg-card)]">
              <option>Invoice match</option>
              <option>Access removal</option>
            </select>
          </label>

          <label className="flex flex-col gap-1">
            File (up to 5 MB)
            <input name="file" type="file" required className="rounded border p-2" />
          </label>

          <button type="submit" className="primary-button">
            Upload
          </button>
        </form>

        {error && (
          <p role="alert" className="mt-3 text-[var(--high)]">
            {error}
          </p>
        )}
      </section>

      <section className="dashboard-card mt-6">
        <div className="section-heading">
          <h2>Uploaded evidence</h2>
        </div>

        {rows.length === 0 ? (
          <p>No evidence yet. Upload a file above.</p>
        ) : (
          <div className="table-wrapper">
            <table className="projects-table">
              <thead>
                <tr>
                  <th>TITLE</th>
                  <th>CONTROL TEST</th>
                  <th>FILE</th>
                  <th>ACTION</th>
                </tr>
              </thead>
              <tbody>
                {rows.map((row) => (
                  <tr key={row.id}>
                    <td className="project-name">{row.title}</td>
                    <td>{row.test}</td>
                    <td>{row.file}</td>
                    <td>
                      <button
                        type="button"
                        className="text-link"
                        onClick={() => setRows(rows.filter((r) => r.id !== row.id))}
                      >
                        Remove
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </DashboardLayout>
  );
}