"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useState } from "react";

import DashboardLayout from "../../../components/DashboardLayout";
import { customFields } from "../../../components/Form";
import Loaded from "../../../components/Loaded";
import Rating from "../../../components/Rating";
import { useProject, useUser } from "../../../components/Session";
import { api } from "../../../lib/api";
import { useApi } from "../../../lib/useApi";
import { usePeople } from "../../../lib/usePeople";
import ActionForm from "../../actions/ActionForm";
import ActionItem from "../../actions/ActionItem";
import IssueForm, { PARTS, useTestNames } from "../IssueForm";
import IssueStatus from "../IssueStatus";

export default function IssuePage() {
  const { id } = useParams();
  const { label } = useProject();
  const result = useApi(`/issues/${id}`);

  return (
    <DashboardLayout>
      <Link href="/issues" className="text-link">
        ← All {label("issue", "many").toLowerCase()}
      </Link>
      <div className="mt-5">
        <Loaded result={result}>
          {(issue) => <InItsProject issue={issue} onChange={result.reload} />}
        </Loaded>
      </div>
    </DashboardLayout>
  );
}

/** The labels and scales come from the project in the sidebar, so it has to be the right one. */
function InItsProject({ issue, onChange }) {
  const { project, projects, choose } = useProject();
  if (!project || project.id === issue.project_id) {
    return <Issue issue={issue} onChange={onChange} />;
  }
  return (
    <>
      <p className="mb-4">
        This belongs to another project: {projects.find((p) => p.id === issue.project_id)?.name}.
      </p>
      <button className="primary-button" onClick={() => choose(issue.project_id)}>
        Switch to that project
      </button>
    </>
  );
}

function Issue({ issue, onChange }) {
  const { can } = useUser();
  const { project, label } = useProject();
  const [editing, setEditing] = useState(false);
  const [error, setError] = useState("");
  const test = useTestNames().find((t) => t.id === issue.test_id);
  const closed = issue.status === "closed";

  async function setStatus(status) {
    setError("");
    try {
      await api(`/issues/${issue.id}`, { method: "PATCH", body: { status } });
      onChange();
    } catch (problem) {
      setError(problem.fields.status ?? problem.message);
    }
  }

  const details = [
    ...PARTS.map(([name, title]) => [title, issue[name]]),
    [label("test"), test?.name],
    ...customFields(project?.settings, "issue").map((f) => [f.label, issue.custom[f.key]]),
  ].filter(([, value]) => value !== undefined && value !== null && value !== "");

  return (
    <>
      <div className="dashboard-header">
        <div>
          <p className="eyebrow">I{issue.id}</p>
          <h1 className="page-heading">{issue.title}</h1>
          <p className="flex flex-wrap items-center gap-4">
            <Rating value={issue.severity} scale={project?.settings.severities} />
            <IssueStatus status={issue.status} />
          </p>
        </div>

        {can("edit", "issue") && !editing && (
          <div className="flex items-center gap-5">
            <button className="text-link" onClick={() => setStatus(closed ? "open" : "closed")}>
              {closed ? "Open again" : "Close"}
            </button>
            <button className="primary-button" onClick={() => setEditing(true)}>
              Edit
            </button>
          </div>
        )}
      </div>

      {error && (
        <p role="alert" className="mb-5 text-[var(--high)]">
          {error}
        </p>
      )}

      <section className="dashboard-card mb-6">
        {editing ? (
          <IssueForm
            issue={issue}
            onSaved={() => {
              setEditing(false);
              onChange();
            }}
            onCancel={() => setEditing(false)}
          />
        ) : details.length === 0 ? (
          <p>Nothing written yet.</p>
        ) : (
          <dl className="grid gap-5">
            {details.map(([title, value]) => (
              <div key={title}>
                <dt className="text-sm text-[var(--text-muted)]">{title}</dt>
                <dd className="mt-1 whitespace-pre-line">{value}</dd>
              </div>
            ))}
          </dl>
        )}
      </section>

      <Actions issue={issue} />
    </>
  );
}

function Actions({ issue }) {
  const { can } = useUser();
  const { label, inProject } = useProject();
  const { nameOf } = usePeople();
  const [adding, setAdding] = useState(false);
  const all = useApi(inProject("/actions"));
  const own = { ...all, data: all.data?.filter((action) => action.issue_id === issue.id) };

  return (
    <section className="dashboard-card">
      <div className="section-heading">
        <h2>{label("action", "many")}</h2>
        {can("create", "action") && !adding && (
          <button className="text-link" onClick={() => setAdding(true)}>
            + Add
          </button>
        )}
      </div>

      {adding && (
        <div className="mb-6 max-w-2xl">
          <ActionForm
            issueId={issue.id}
            onSaved={() => {
              setAdding(false);
              all.reload();
            }}
            onCancel={() => setAdding(false)}
          />
        </div>
      )}

      <Loaded result={own} empty={`No ${label("action", "many").toLowerCase()} yet.`}>
        {(actions) => (
          <ul>
            {actions.map((action) => (
              <ActionItem key={action.id} action={action} nameOf={nameOf} onChange={all.reload} />
            ))}
          </ul>
        )}
      </Loaded>
    </section>
  );
}
