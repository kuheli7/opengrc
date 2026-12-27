"use client";

import { useState } from "react";

import DashboardLayout from "../../components/DashboardLayout";
import HistoryList, { useKinds } from "../../components/HistoryList";
import NoProject from "../../components/NoProject";
import { useProject } from "../../components/Session";

const KINDS = [
  "project",
  "objective",
  "risk",
  "control",
  "controltest",
  "sample",
  "evidence",
  "flag",
  "signoff",
  "issue",
  "action",
];

export default function HistoryPage() {
  const { project } = useProject();
  const kindOf = useKinds();
  const [kind, setKind] = useState("");

  return (
    <DashboardLayout>
      <div className="dashboard-header">
        <div>
          <p className="eyebrow">REPORT</p>
          <h1 className="page-heading">History</h1>
          <p className="page-subtitle">Who changed what, newest first.</p>
        </div>

        <label className="flex items-center gap-3">
          Show
          <select
            value={kind}
            onChange={(event) => setKind(event.target.value)}
            className="rounded border border-[var(--border)] bg-[var(--bg-main)] p-2"
          >
            <option value="">Everything</option>
            {KINDS.map((model) => (
              <option key={model} value={model}>
                {kindOf(model)}
              </option>
            ))}
          </select>
        </label>
      </div>

      <section className="dashboard-card">
        {project ? (
          <HistoryList
            path={`/history?project=${project.id}${kind && `&model=${kind}`}`}
          />
        ) : (
          <NoProject />
        )}
      </section>
    </DashboardLayout>
  );
}
