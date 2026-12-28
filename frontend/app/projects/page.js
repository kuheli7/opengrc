"use client";

import { useState } from "react";

import DashboardLayout from "../../components/DashboardLayout";
import { useProject, useUser } from "../../components/Session";
import ProjectForm from "./ProjectForm";

export default function ProjectsPage() {
  const { can } = useUser();
  const { projects, project, choose, reloadProjects } = useProject();

  const [adding, setAdding] = useState(false);
  const [editing, setEditing] = useState(null);

  function handleSaved(saved) {
    reloadProjects();
    choose(saved.id);
    setAdding(false);
    setEditing(null);
  }

  return (
    <DashboardLayout>
      <div className="dashboard-header">
        <div>
          <p className="eyebrow">WORKSPACE</p>
          <h1 className="page-heading">Projects</h1>
          <p className="page-subtitle">
            Manage audit projects and their progress.
          </p>
        </div>

        {can("create", "project") && !adding && !editing && (
          <button
            className="primary-button"
            onClick={() => setAdding(true)}
          >
            + New Project
          </button>
        )}
      </div>

      {adding && (
        <section className="dashboard-card mb-6">
          <div className="section-heading">
            <h2>New Project</h2>
          </div>

          <ProjectForm
            key="new"
            onSaved={handleSaved}
            onCancel={() => setAdding(false)}
          />
        </section>
      )}

      {editing && (
        <section className="dashboard-card mb-6">
          <div className="section-heading">
            <h2>Edit Project — {editing.name}</h2>
          </div>

          <ProjectForm
            key={editing.id}
            initial={editing}
            onSaved={handleSaved}
            onCancel={() => setEditing(null)}
          />
        </section>
      )}

      <section className="dashboard-card">
        <div className="section-heading">
          <h2>All Projects</h2>
          <span className="text-sm text-[var(--text-muted)]">
            {projects.length} projects
          </span>
        </div>

        {projects.length === 0 ? (
          <p className="py-6 text-[var(--text-muted)]">
            No projects available yet.
          </p>
        ) : (
          <div className="table-wrapper">
            <table className="projects-table">
              <thead>
                <tr>
                  <th>REF</th>
                  <th>PROJECT NAME</th>
                  <th>PROJECT TYPE</th>
                  <th>STATUS</th>
                  <th>START DATE</th>
                  <th>END DATE</th>
                  <th>SELECTION</th>
                  <th>ACTIONS</th>
                </tr>
              </thead>

              <tbody>
                {projects.map((item) => (
                  <tr key={item.id}>
                    <td>P{item.id}</td>

                    <td className="project-name">
                      {item.name}
                    </td>

                    <td>{item.type_name}</td>

                    <td>
                      <span className="capitalize">
                        {item.status}
                      </span>
                    </td>

                    <td>{item.start_date || "—"}</td>
                    <td>{item.end_date || "—"}</td>

                    <td>
                      <button
                        className="text-link"
                        onClick={() => choose(item.id)}
                        disabled={project?.id === item.id}
                      >
                        {project?.id === item.id
                          ? "Selected"
                          : "Select"}
                      </button>
                    </td>

                    <td>
                      {can("edit", "project") && (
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