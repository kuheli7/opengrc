"use client";

import DashboardLayout from "../../components/DashboardLayout";
import Loaded from "../../components/Loaded";
import { useApi } from "../../lib/useApi";

export default function AiRunsPage() {
  const runs = useApi("/ai/runs");

  return (
    <DashboardLayout>
      <div className="dashboard-header">
        <div>
          <p className="eyebrow">REPORT</p>
          <h1 className="page-heading">AI run log</h1>
          <p className="page-subtitle">The latest 100 AI runs, newest first.</p>
        </div>
      </div>

      <section className="dashboard-card">
        <Loaded result={runs} empty="No AI runs yet.">
          {(rows) => (
            <div className="table-wrapper">
              <table className="projects-table">
                <thead>
                  <tr>
                    <th>TIME</th>
                    <th>FEATURE</th>
                    <th>USER</th>
                    <th>RESULT</th>
                    <th>REVIEW</th>
                  </tr>
                </thead>
                <tbody>
                  {rows.map((run) => (
                    <tr key={run.id}>
                      <td>{new Date(run.created_at).toLocaleString()}</td>
                      <td>{run.feature.replaceAll("_", " ")}</td>
                      <td>{run.user}</td>
                      <td>{run.ok ? (run.cached ? "OK (reused)" : "OK") : run.error}</td>
                      <td>{run.status}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Loaded>
      </section>
    </DashboardLayout>
  );
}
