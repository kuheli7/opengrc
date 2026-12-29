"use client";

import { useState } from "react";

import DashboardLayout from "../../components/DashboardLayout";
import { useUser } from "../../components/Session";
import { useApi } from "../../lib/useApi";
import ProjectTypeForm from "./ProjectTypeForm";

export default function SettingsPage() {
  const { can } = useUser();
  const {
    data: projectTypes = [],
    error,
    loading,
    reload,
  } = useApi("/project-types");

  const [adding, setAdding] = useState(false);
  const [editing, setEditing] = useState(null);

  function handleSaved() {
    reload();
    setAdding(false);
    setEditing(null);
  }

  if (!can("view", "projecttype")) {
    return (
      <DashboardLayout>
        <section className="dashboard-card">
          <h1 className="page-heading">Access denied</h1>
          <p>You don&apos;t have permission to view project type settings.</p>
        </section>
      </DashboardLayout>
    );
  }

  return (
    <DashboardLayout>
      <div className="dashboard-header">
        <div>
          <p className="eyebrow">CONFIGURATION</p>
          <h1 className="page-heading">Settings</h1>
          <p className="page-subtitle">
            Manage project types, labels, rating scales and other settings.
          </p>
          <p className="text-sm text-[var(--text-muted)] mt-2">
            Changes only apply to new projects.
          </p>
        </div>

        {can("create", "projecttype") && !adding && !editing && (
          <button
            className="primary-button"
            onClick={() => setAdding(true)}
          >
            + New Project Type
          </button>
        )}
      </div>

      {adding && (
        <section className="dashboard-card mb-6">
          <div className="section-heading">
            <h2>New Project Type</h2>
          </div>

          <ProjectTypeForm
            key="new"
            onSaved={handleSaved}
            onCancel={() => setAdding(false)}
          />
        </section>
      )}

      {editing && (
        <section className="dashboard-card mb-6">
          <div className="section-heading">
            <h2>Edit Project Type — {editing.name}</h2>
          </div>

          <ProjectTypeForm
            key={editing.id}
            initial={editing}
            onSaved={handleSaved}
            onCancel={() => setEditing(null)}
          />
        </section>
      )}

      <section className="dashboard-card">
        <div className="section-heading">
          <h2>Project Types</h2>
          <span className="text-sm text-[var(--text-muted)]">
            {projectTypes.length} project types
          </span>
        </div>

        {loading ? (
          <p className="py-6 text-[var(--text-muted)]">
            Loading project types...
          </p>
        ) : error ? (
          <p role="alert" className="py-6 text-[var(--high)]">
            {error.message}
          </p>
        ) : projectTypes.length === 0 ? (
          <p className="py-6 text-[var(--text-muted)]">
            No project types available yet.
          </p>
        ) : (
          <div className="table-wrapper">
            <table className="projects-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>PROJECT TYPE</th>
                  <th>CUSTOM FIELDS</th>
                  <th>TESTING ROUNDS</th>
                  <th>ACTIONS</th>
                </tr>
              </thead>

              <tbody>
                {projectTypes.map((item) => (
                  <tr key={item.id}>
                    <td>{item.id}</td>

                    <td className="project-name">{item.name}</td>

                    <td>{item.settings?.custom_fields?.length ?? 0}</td>

                    <td>
                      {item.settings?.rounds?.join(", ") || "—"}
                    </td>

                    <td>
                      {can("edit", "projecttype") && (
                        <button
                          className="text-link"
                          onClick={() => {
                            setAdding(false);
                            setEditing(item);
                          }}
                        >
                          Edit
                        </button>
                      )}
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