"use client";

import { useState } from "react";

import { DraftBar, useDraft } from "../../components/AiDraft";
import AuditProgress from "../../components/AuditProgress";
import DashboardLayout from "../../components/DashboardLayout";
import { Form, Text } from "../../components/Form";
import Loaded from "../../components/Loaded";
import NoProject from "../../components/NoProject";
import { useProject, useUser } from "../../components/Session";
import { api } from "../../lib/api";
import { useApi } from "../../lib/useApi";

export default function ReportPage() {
  const { project, label } = useProject();

  return (
    <DashboardLayout>
      <div className="dashboard-header">
        <div>
          <p className="eyebrow">REPORT</p>
          <h1 className="page-heading">Audit report</h1>
          <p className="page-subtitle">Write the summary, then download the report.</p>
        </div>

        {project && (
          <div className="flex items-center gap-5">
            <a className="text-link" href={`/api/projects/${project.id}/export.xlsx`}>
              Download Excel
            </a>
            <a className="primary-button" href={`/api/projects/${project.id}/export.docx`}>
              Download Word
            </a>
          </div>
        )}
      </div>

      {project ? (
        <>
          <section className="dashboard-card mb-6">
            <div className="section-heading">
              <div>
                <h2>How far we are</h2>
                <p>The report shows the {label("project").toLowerCase()} as it is right now.</p>
              </div>
            </div>
            <AuditProgress />
          </section>

          {/* The key starts again for another project, so an open form never saves to the wrong one. */}
          <Summary key={project.id} />
        </>
      ) : (
        <section className="dashboard-card">
          <NoProject />
        </section>
      )}
    </DashboardLayout>
  );
}

function Summary() {
  const { can } = useUser();
  const { project, label, reloadProjects } = useProject();
  const [editing, setEditing] = useState(false);
  // The project in the sidebar may be older than what someone else wrote just now.
  const latest = useApi(`/projects/${project.id}`);
  const summary = latest.data;

  const parts = [
    ["summary_overview", "Overview", "how the audit went"],
    ["summary_main_issues", `Main ${label("issue", "many").toLowerCase()}`, "the most serious ones"],
    ["summary_next_steps", "Next steps", "what still has to be done"],
  ];
  const written = parts.filter(([name]) => summary?.[name]);

  return (
    <section className="dashboard-card">
      <div className="section-heading">
        <div>
          <h2>Summary</h2>
          <p>Comes first in the Word report. Parts you leave empty are left out.</p>
        </div>
        {can("edit", "project") && summary && !editing && (
          <button className="text-link" onClick={() => setEditing(true)}>
            {written.length ? "Edit" : "Write it"}
          </button>
        )}
      </div>

      {editing ? (
        <SummaryForm
          parts={parts}
          summary={summary}
          onSaved={() => {
            setEditing(false);
            latest.reload();
            reloadProjects();
          }}
          onCancel={() => setEditing(false)}
        />
      ) : !summary ? (
        <Loaded result={latest} />
      ) : written.length === 0 ? (
        <p>Nothing written yet.</p>
      ) : (
        <dl className="grid gap-5">
          {written.map(([name, title]) => (
            <div key={name}>
              <dt className="text-sm text-[var(--text-muted)]">{title}</dt>
              <dd className="mt-1 whitespace-pre-line">{summary[name]}</dd>
            </div>
          ))}
        </dl>
      )}
    </section>
  );
}

function SummaryForm({ parts, summary, onSaved, onCancel }) {
  const ai = useDraft("summary_");

  async function save(values) {
    // Send only what changed, so the parts someone else edited stay as they are.
    const changed = Object.entries(values).filter(([name, text]) => text !== summary[name]);
    if (changed.length > 0) {
      const body = Object.fromEntries(changed);
      await api(`/projects/${summary.id}`, { method: "PATCH", body });
    }
    await ai.saved(values);
    onSaved();
  }

  function cancel() {
    ai.reject();
    onCancel();
  }

  return (
    <Form save={save} onCancel={cancel}>
      <DraftBar ai={ai} path={`/projects/${summary.id}/summary-draft`}>
        <p className="text-sm text-[var(--text-secondary)]">
          To point to a record, write its reference, such as [T1], [I2] or [A3].
        </p>
      </DraftBar>
      {parts.map(([name, title, hint]) => (
        <Text
          key={name}
          long
          rows={4}
          label={title}
          hint={hint}
          name={name}
          defaultValue={summary[name]}
        />
      ))}
    </Form>
  );
}
