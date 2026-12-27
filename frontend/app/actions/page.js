"use client";

import { useState } from "react";

import DashboardLayout from "../../components/DashboardLayout";
import Loaded from "../../components/Loaded";
import { useProject, useUser } from "../../components/Session";
import { useApi } from "../../lib/useApi";
import { usePeople } from "../../lib/usePeople";
import ActionItem from "./ActionItem";

// Django sorts them by due date. What is finished needs no attention, so it goes to the end.
const doneLast = (a, b) => (a.status === "done") - (b.status === "done");

export default function ActionsPage() {
  const { user } = useUser();
  const { label, inProject } = useProject();
  const { nameOf } = usePeople();
  const actions = useApi(inProject("/actions"));
  const { data: issues = [] } = useApi(inProject("/issues"));
  const [filter, setFilter] = useState("all");

  const many = label("action", "many");
  const filters = {
    all: ["All", () => true],
    mine: ["Mine", (action) => action.owner_id === user.id],
    open: ["Open", (action) => action.status === "open"],
    submitted: ["Waiting for review", (action) => action.status === "submitted"],
    done: ["Done", (action) => action.status === "done"],
  };

  return (
    <DashboardLayout>
      <div className="dashboard-header">
        <div>
          <p className="eyebrow">REVIEW &amp; ACTIONS</p>
          <h1 className="page-heading">{many}</h1>
          <p className="page-subtitle">Who fixes what, and by when.</p>
        </div>
      </div>

      <section className="dashboard-card">
        <Loaded
          result={actions}
          empty={`No ${many.toLowerCase()} yet. Open one of the ${label("issue", "many").toLowerCase()} to add one.`}
        >
          {(rows) => (
            <>
              <label className="flex items-center gap-3">
                Show
                <select
                  value={filter}
                  onChange={(event) => setFilter(event.target.value)}
                  className="rounded border border-[var(--border)] bg-[var(--bg-main)] p-2"
                >
                  {Object.entries(filters).map(([key, [text, matches]]) => (
                    <option key={key} value={key}>
                      {text} ({rows.filter(matches).length})
                    </option>
                  ))}
                </select>
              </label>

              <ul>
                {rows.filter(filters[filter][1]).sort(doneLast).map((action) => (
                  <ActionItem
                    key={action.id}
                    action={action}
                    issueTitle={issues.find((issue) => issue.id === action.issue_id)?.title}
                    nameOf={nameOf}
                    onChange={actions.reload}
                  />
                ))}
              </ul>
            </>
          )}
        </Loaded>
      </section>
    </DashboardLayout>
  );
}
