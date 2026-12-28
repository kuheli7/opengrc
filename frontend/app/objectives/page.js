"use client";

import { useState } from "react";

import DashboardLayout from "../../components/DashboardLayout";
import Loaded from "../../components/Loaded";
import { useProject, useUser } from "../../components/Session";
import { useApi } from "../../lib/useApi";
import ObjectiveForm from "./ObjectiveForm";

export default function ObjectivesPage() {
  const { can } = useUser();
  const { project, label, inProject } = useProject();
  const objectives = useApi(inProject("/objectives"));

  const [adding, setAdding] = useState(false);
  const [editing, setEditing] = useState(null);

  const one = label("objective").toLowerCase();
  const many = label("objective", "many").toLowerCase();

  function handleSaved() {
    setAdding(false);
    setEditing(null);
    objectives.reload();
  }

  return (
    <DashboardLayout>
      <div className="dashboard-header">
        <div>
          <p className="eyebrow">AUDIT PLANNING</p>
          <h1 className="page-heading">
            {label("objective", "many")}
          </h1>
          <p className="page-subtitle">
            Define what this audit needs to achieve.
          </p>
        </div>

        {project &&
          can("create", "objective") &&
          !adding &&
          !editing && (
            <button
              className="primary-button"
              onClick={() => setAdding(true)}
            >
              + New {one}
            </button>
          )}
      </div>

      {!project ? (
        <section className="dashboard-card">
          <p>Please select a project to view its objectives.</p>
        </section>
      ) : (
        <>
          {adding && (
            <section className="dashboard-card mb-6">
              <div className="section-heading">
                <h2>New {one}</h2>
              </div>

              <ObjectiveForm
                key="new"
                projectId={project.id}
                onSaved={handleSaved}
                onCancel={() => setAdding(false)}
              />
            </section>
          )}

          {editing && (
            <section className="dashboard-card mb-6">
              <div className="section-heading">
                <h2>Edit {one}</h2>
              </div>

              <ObjectiveForm
                key={editing.id}
                projectId={project.id}
                initial={editing}
                onSaved={handleSaved}
                onCancel={() => setEditing(null)}
              />
            </section>
          )}

          <section className="dashboard-card">
            <div className="section-heading">
              <h2>
                {many} for {project.name}
              </h2>
            </div>

            <Loaded result={objectives} empty={`No ${many} yet.`}>
              {(rows) => (
                <div className="flex flex-col gap-4">
                  {rows.map((objective) => (
                    <article
                      key={objective.id}
                      className="rounded-lg border border-[var(--border)] p-4"
                    >
                      <div className="flex items-start justify-between gap-4">
                        <div>
                          <p className="text-sm text-[var(--text-muted)]">
                            Objective O{objective.id}
                          </p>

                          <h3 className="mt-1 font-semibold">
                            {objective.title}
                          </h3>

                          {objective.description && (
                            <p className="mt-2 text-sm text-[var(--text-muted)]">
                              {objective.description}
                            </p>
                          )}
                        </div>

                        {can("edit", "objective") && (
                          <button
                            className="text-link shrink-0"
                            onClick={() => {
                              setAdding(false);
                              setEditing(objective);
                            }}
                          >
                            Edit
                          </button>
                        )}
                      </div>
                    </article>
                  ))}
                </div>
              )}
            </Loaded>
          </section>
        </>
      )}
    </DashboardLayout>
  );
}