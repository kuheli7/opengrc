"use client";

import { useState } from "react";

import { api } from "../../lib/api";

const RESULTS = { pass: "Pass", fail: "Fail", not_found: "Not found" };
const MAX_TEXT = 20000;

async function readText(rows) {
  const texts = await Promise.all(
    rows.map(async (row) => {
      const response = await fetch(`/api/evidence/${row.id}/file`);
      if (!response.ok) throw new Error(`Could not read "${row.title}".`);
      return response.text();
    }),
  );
  const text = texts.join("\n");
  if (text.includes("\u0000") || text.includes("\ufffd")) {
    throw new Error("Only text files, such as CSV or TXT, can be checked.");
  }
  if (text.length > MAX_TEXT) throw new Error("This evidence is too long to check.");
  return text;
}

export default function AiCheck({ sample, test, files, onClose }) {
  const [draft, setDraft] = useState(null);
  const [results, setResults] = useState([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function run() {
    setBusy(true);
    setError("");
    try {
      const inputs = { attributes: test.attributes, evidence: await readText(files) };
      const body = { feature: "evidence_checker", inputs };
      const reply = await api("/ai/drafts", { method: "POST", body });
      if (!reply.output) throw new Error(reply.error);
      setDraft(reply);
      setResults(reply.output.results);
    } catch (problem) {
      setError(problem.message);
    }
    setBusy(false);
  }

  function change(index, result) {
    setResults(results.map((row, i) => (i === index ? { ...row, result } : row)));
  }

  async function save() {
    setBusy(true);
    setError("");
    try {
      const lines = results.map((r) => `${r.attribute}: ${RESULTS[r.result]}`);
            const { notes } = await api(`/samples/${sample.id}`); 
      const body = { notes: [notes, ...lines].filter(Boolean).join("\n") }; 
      if (results.some((r) => r.result === "fail")) body.result = "exception";
      else if (results.every((r) => r.result === "pass")) body.result = "passed";
      await api(`/samples/${sample.id}`, { method: "PATCH", body });

      const edited = results.some((r, i) => r.result !== draft.output.results[i].result);
      const review = edited ? { accept: true, edited: { results } } : { accept: true };
      await api(`/ai/drafts/${draft.id}/review`, { method: "POST", body: review });
      onClose(true);
    } catch (problem) {
      setError(problem.message);
      setBusy(false);
    }
  }

  async function reject() {
    try {
      await api(`/ai/drafts/${draft.id}/review`, { method: "POST", body: { accept: false } });
      onClose(false);
    } catch (problem) {
      setError(problem.message);
    }
  }

  return (
    <section className="dashboard-card mb-6">
      <div className="section-heading">
        <h2>AI check: sample {sample.reference}</h2>
      </div>

      {error && (
        <p role="alert" className="mb-3 text-[var(--high)]">
          {error}
        </p>
      )}

      {!draft ? (
        <div className="flex gap-4">
          <button type="button" className="primary-button" disabled={busy} onClick={run}>
            {busy ? "Checking…" : "Start check"}
          </button>
          <button type="button" className="text-link" onClick={() => onClose(false)}>
            Cancel
          </button>
        </div>
      ) : (
        <>
          <p className="mb-3">AI suggestion. Check every result before you save.</p>
          {results.map((row, index) => (
            <div key={row.attribute} className="mb-3 border-l-4 border-[var(--accent)] pl-3">
              <label className="flex flex-wrap items-center gap-3">
                {row.attribute}
                <select
                  value={row.result}
                  onChange={(event) => change(index, event.target.value)}
                  className="rounded border p-1 bg-[var(--bg-card)]"
                >
                  {Object.entries(RESULTS).map(([value, name]) => (
                    // A pass or fail needs a quote, so it cannot replace "not found".
                    <option
                      key={value}
                      value={value}
                      disabled={value !== "not_found" && !row.quote}
                    >
                      {name}
                    </option>
                  ))}
                </select>
              </label>
              <p>{row.reason}</p>
              {row.quote && <p className="text-sm">Quote: {row.quote}</p>}
            </div>
          ))}
          <div className="flex gap-4">
            <button type="button" className="primary-button" disabled={busy} onClick={save}>
              Save to sample
            </button>
            <button type="button" className="text-link" disabled={busy} onClick={reject}>
              Reject
            </button>
          </div>
        </>
      )}
    </section>
  );
}