"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

import DashboardLayout from "../../components/DashboardLayout";
import Loaded from "../../components/Loaded";
import Rating from "../../components/Rating";
import { useProject, useUser } from "../../components/Session";
import { useApi } from "../../lib/useApi";
import IssueForm from "./IssueForm";
import IssueStatus from "./IssueStatus";

export default function IssuesPage() {
  const { can } = useUser();
  const { project, label, inProject } = useProject();
  const issues = useApi(inProject("/issues"));
  const { data: actions = [] } = useApi(inProject("/actions"));
  const [filter, setFilter] = useState("");
  const [adding, setAdding] = useState(false);
  const router = useRouter();

  const one = label("issue").toLowerCase();
  const many = label("issue", "many").toLowerCase();

  function progress(issue) {
    const own = actions.filter((action) => action.issue_id === issue.id);
    const done = own.filter((action) => action.status === "done");
    return own.length ? `${done.length} of ${own.length} done` : "None yet";
  }

  return (
    <DashboardLayout>
      <div className="dashboard-header">
        <div>
          <p className="eyebrow">REVIEW &amp; ACTIONS</p>
          <h1 className="page-heading">{label("issue", "many")}</h1>
          <p className="page-subtitle">What went wrong, and what is being done about it.</p>
        </div>

        {project && can("create", "issue") && !adding && (
          <button className="primary-button" onClick={() => setAdding(true)}>
            + New {one}
          </button>
        )}
      </div>

      {adding && (
        <section className="dashboard-card mb-6">
          <div className="section-heading">
            <h2>New {one}</h2>
          </div>
          <IssueForm
            // Another project starts a new form, so this one is never saved to the wrong project.
            key={project?.id}
            onSaved={(issue) => {
              // Next.js keeps this page in the background, so the form would still be open.
              setAdding(false);
              router.push(`/issues/${issue.id}`);
            }}
            onCancel={() => setAdding(false)}
          />
        </section>
      )}

      <section className="dashboard-card">
        <Loaded result={issues} empty={`No ${many} yet.`}>
          {(rows) => {
            const shown = rows.filter((issue) => !filter || issue.status === filter);
            return (
              <>
                <label className="mb-4 flex items-center gap-3">
                  Show
                  <select
                    value={filter}
                    onChange={(event) => setFilter(event.target.value)}
                    className="rounded border border-[var(--border)] bg-[var(--bg-main)] p-2"
                  >
                    <option value="">All</option>
                    <option value="open">Open</option>
                    <option value="closed">Closed</option>
                  </select>
                </label>

                {shown.length === 0 ? (
                  <p>
                    No {filter} {many}.
                  </p>
                ) : (
                  <div className="table-wrapper">
                    <table className="projects-table">
                      <thead>
                        <tr>
                          <th>REF</th>
                          <th>TITLE</th>
                          <th>SEVERITY</th>
                          <th>{label("action", "many").toUpperCase()}</th>
                          <th>STATUS</th>
                        </tr>
                      </thead>
                      <tbody>
                        {shown.map((issue) => (
                          <tr key={issue.id}>
                            <td>I{issue.id}</td>
                            <td className="project-name">
                              <Link href={`/issues/${issue.id}`} className="hover:underline">
                                {issue.title}
                              </Link>
                            </td>
                            <td>
                              <Rating value={issue.severity} scale={project?.settings.severities} />
                            </td>
                            <td>{progress(issue)}</td>
                            <td>
                              <IssueStatus status={issue.status} />
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </>
            );
          }}
        </Loaded>
      </section>
    </DashboardLayout>
  );
}
