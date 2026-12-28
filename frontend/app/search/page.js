"use client";

import Link from "next/link";
import { useState } from "react";

import DashboardLayout from "../../components/DashboardLayout";
import Loaded from "../../components/Loaded";
import { useProject } from "../../components/Session";
import { useApi } from "../../lib/useApi";

const PAGES = {
  project: "/projects",
  objective: "/objectives",
  risk: "/risks-controls",
  control: "/risks-controls",
  controltest: "/testing",
  evidence: "/evidence",
  issue: "/issues",
  action: "/actions",
};

export default function SearchPage() {
  const { label, choose } = useProject();
  const [text, setText] = useState("");
  const [query, setQuery] = useState("");
  const results = useApi(query ? `/search?q=${encodeURIComponent(query)}` : null);

  const kindName = (kind) =>
    kind === "evidence" ? "Evidence" : label(kind === "controltest" ? "test" : kind);

  return (
    <DashboardLayout>
      <div className="dashboard-header">
        <div>
          <p className="eyebrow">WORKSPACE</p>
          <h1 className="page-heading">Search</h1>
          <p className="page-subtitle">Find records across all your audits.</p>
        </div>
      </div>

      <form
        className="mb-6 flex gap-3"
        onSubmit={(event) => {
          event.preventDefault();
          setQuery(text.trim());
        }}
      >
        <input
          type="search"
          value={text}
          onChange={(event) => setText(event.target.value)}
          aria-label="Search"
          placeholder="Type a word, for example: invoice"
          className="w-full rounded border border-[var(--border)] bg-[var(--bg-main)] p-2"
        />
        <button className="primary-button">Search</button>
      </form>

      {query && (
        <section className="dashboard-card">
          <Loaded result={results} empty="Nothing found.">
            {(rows) => (
              <ul>
                {rows.map((row) => (
                  <li key={`${row.kind}-${row.id}`} className="py-2">
                    <Link
                      className="text-link"
                      href={row.kind === "issue" ? `/issues/${row.id}` : PAGES[row.kind]}
                      onClick={() => choose(row.project_id)}
                    >
                      {kindName(row.kind)}: {row.title}
                    </Link>
                  </li>
                ))}
              </ul>
            )}
          </Loaded>
        </section>
      )}
    </DashboardLayout>
  );
}
