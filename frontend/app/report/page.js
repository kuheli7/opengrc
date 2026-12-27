"use client";

import { useState } from "react";

import AuditProgress from "../../components/AuditProgress";
import DashboardLayout from "../../components/DashboardLayout";
import { Form, Text } from "../../components/Form";
import NoProject from "../../components/NoProject";
import { useProject, useUser } from "../../components/Session";
import { api } from "../../lib/api";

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

  const parts = [
    ["summary_overview", "Overview", "how the audit went"],
    ["summary_main_issues", `Main ${label("issue", "many").toLowerCase()}`, "the most serious ones"],
    ["summary_next_steps", "Next steps", "what still has to be done"],
  ];
  const written = parts.filter(([name]) => project[name]);

  async function save(body) {
    await api(`/projects/${project.id}`, { method: "PATCH", body });
    setEditing(false);
    reloadProjects();
  }

  return (
    <section className="dashboard-card">
      <div className="section-heading">
        <div>
          <h2>Summary</h2>
          <p>Comes first in the Word report. Parts you leave empty are left out.</p>
        </div>
        {can("edit", "project") && !editing && (
          <button className="text-link" onClick={() => setEditing(true)}>
            {written.length ? "Edit" : "Write it"}
          </button>
        )}
      </div>

      {editing ? (
        <Form save={save} onCancel={() => setEditing(false)}>
          <p className="text-sm text-[var(--text-secondary)]">
            To point to a record, write its reference, such as [T1], [I2] or [A3].
          </p>
          {parts.map(([name, title, hint]) => (
            <Text
              key={name}
              long
              rows={4}
              label={title}
              hint={hint}
              name={name}
              defaultValue={project[name]}
            />
          ))}
        </Form>
      ) : written.length === 0 ? (
        <p>Nothing written yet.</p>
      ) : (
        <dl className="grid gap-5">
          {written.map(([name, title]) => (
            <div key={name}>
              <dt className="text-sm text-[var(--text-muted)]">{title}</dt>
              <dd className="mt-1 whitespace-pre-line">{project[name]}</dd>
            </div>
          ))}
        </dl>
      )}
    </section>
  );
}
