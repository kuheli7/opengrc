"use client";

import Link from "next/link";

import DashboardLayout from "../components/DashboardLayout";
import Loaded from "../components/Loaded";
import { levelOf } from "../components/Rating";
import { useProject, useUser } from "../components/Session";
import { useApi } from "../lib/useApi";
import { isLate } from "./actions/ActionItem";

const STATUS_COLORS = { testing: "in-progress", reporting: "under-review", closed: "completed" };

export default function Home() {
  const { can } = useUser();
  const { label } = useProject();

  return (
    <DashboardLayout>
      <div className="dashboard-header">
        <div>
          <p className="eyebrow">OVERVIEW</p>
          <h1 className="page-heading">Dashboard</h1>
          <p className="page-subtitle">
            Welcome back! Here&apos;s what&apos;s happening in your audit workspace.
          </p>
        </div>

        {can("create", "project") && (
          <Link href="/projects" className="primary-button">
            + New {label("project")}
          </Link>
        )}
      </div>

      <Overview />
    </DashboardLayout>
  );
}

function Overview() {
  const { can } = useUser();
  const { project } = useProject();
  // A Business User only has their own actions and the issues those belong to.
  const auditTeam = can("view", "project");
  const results = {
    issues: useApi("/issues"),
    actions: useApi("/actions"),
    controls: useApi(auditTeam ? "/controls" : null),
    tests: useApi(auditTeam ? "/tests" : null),
    signOffs: useApi(auditTeam ? "/sign-offs" : null),
    flags: useApi(auditTeam ? "/flags" : null),
  };

  const all = Object.values(results);
  const failed = all.find((result) => result.error);
  if (failed) return <Loaded result={failed} />;
  if (all.some((result) => result.loading)) return <p>Loading…</p>;

  const { issues, actions, controls = [], tests: rows = [], signOffs = [], flags = [] } =
    Object.fromEntries(Object.entries(results).map(([name, result]) => [name, result.data]));

  const projectOf = new Map(controls.map((control) => [control.id, control.project_id]));
  const signed = new Set(signOffs.filter((s) => !s.invalidated_at).map((s) => s.test_id));
  const tests = rows.map((test) => ({
    id: test.id,
    project_id: projectOf.get(test.control_id),
    tester_id: test.tester_id,
    finished: test.result !== "not_concluded",
    signed: signed.has(test.id),
  }));

  return (
    <>
      <Statistics issues={issues} actions={actions} tests={tests} />
      {auditTeam && (
        <div className="dashboard-grid">
          <RecentProjects tests={tests} />
          {project && <RiskOverview />}
        </div>
      )}
      <Pending issues={issues} actions={actions} tests={tests} flags={flags} />
    </>
  );
}

/** The numbers of the whole organization. */
function Statistics({ issues, actions, tests }) {
  const { can } = useUser();
  const { projects, label } = useProject();
  const many = (name) => label(name, "many");
  const allProjects = `In all ${many("project").toLowerCase()}`;

  const openIssues = issues.filter((issue) => issue.status === "open").length;
  const openActions = actions.filter((action) => action.status === "open");
  const closed = projects.filter((project) => project.status === "closed").length;
  const waiting = tests.filter((test) => test.finished && !test.signed).length;

  const stats = can("view", "project")
    ? [
        [`Total ${many("project")}`, projects.length, `${projects.length - closed} not closed yet`, "▣"],
        [`Open ${many("issue")}`, openIssues, allProjects, "⚠"],
        ["Completed Audits", closed, allProjects, "✓"],
        ["Pending Sign-offs", waiting, allProjects, "◷"],
      ]
    : [
        [`Open ${many("action")}`, openActions.length, `${openActions.filter(isLate).length} overdue`, "↗"],
        [`Open ${many("issue")}`, openIssues, `With ${many("action").toLowerCase()} for you`, "⚠"],
      ];

  return (
    <div className="stats-grid">
      {stats.map(([name, value, note, icon]) => (
        <div className="dashboard-card stat-card" key={name}>
          <div className="stat-top">
            <span className="stat-label">{name}</span>
            <span className="stat-icon">{icon}</span>
          </div>

          <h2 className="stat-value">{value}</h2>
          <p className="stat-change">{note}</p>
        </div>
      ))}
    </div>
  );
}

function RecentProjects({ tests }) {
  const { projects, label } = useProject();
  const many = label("project", "many");
  const newest = [...projects].sort((a, b) => b.id - a.id).slice(0, 5);

  return (
    <section className="dashboard-card projects-card">
      <div className="section-heading">
        <div>
          <h2>Recent {many}</h2>
          <p>How many {label("test", "many").toLowerCase()} are finished</p>
        </div>
        <Link href="/projects" className="text-link">
          View all →
        </Link>
      </div>

      {newest.length === 0 ? (
        <p>No {many.toLowerCase()} yet.</p>
      ) : (
        <div className="table-wrapper">
          <table className="projects-table">
            <thead>
              <tr>
                <th>NAME</th>
                <th>TYPE</th>
                <th>STATUS</th>
                <th>PROGRESS</th>
              </tr>
            </thead>

            <tbody>
              {newest.map((project) => {
                const own = tests.filter((test) => test.project_id === project.id);
                const finished = own.filter((test) => test.finished).length;
                return (
                  <tr key={project.id}>
                    <td className="project-name">{project.name}</td>
                    <td>{project.type_name}</td>
                    <td>
                      <span className={`status-badge ${STATUS_COLORS[project.status] ?? ""} capitalize`}>
                        {project.status}
                      </span>
                    </td>
                    <td>
                      {own.length === 0 ? (
                        "None yet"
                      ) : (
                        <div className="progress-container">
                          <div className="progress-track">
                            <div
                              className="progress-fill"
                              style={{ width: `${(finished / own.length) * 100}%` }}
                            ></div>
                          </div>
                          <span>
                            {finished} of {own.length}
                          </span>
                        </div>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}

/** The risks of the chosen project, because every project can have its own scale. */
function RiskOverview() {
  const { project, label, inProject } = useProject();
  const risks = useApi(inProject("/risks"));
  const many = label("risk", "many");
  const scale = project.settings.risk_ratings;

  return (
    <section className="dashboard-card risk-card">
      <div className="section-heading">
        <div>
          <h2>{label("risk")} Overview</h2>
          <p>{project.name}</p>
        </div>
      </div>

      <Loaded result={risks} empty={`No ${many.toLowerCase()} yet.`}>
        {(rows) => (
          <>
            <div className="risk-total">
              <strong>{rows.length}</strong>
              <span>{rows.length === 1 ? label("risk") : many} by rating</span>
            </div>

            <div className="risk-list">
              {[...scale].reverse().map((rating) => {
                const count = rows.filter((risk) => risk.rating === rating).length;
                return (
                  <div key={rating}>
                    <div className="risk-info">
                      <span>{rating}</span>
                      <strong>{count}</strong>
                    </div>

                    <div className="risk-track">
                      <div
                        className={`risk-fill ${levelOf(rating, scale)}`}
                        style={{ width: `${(count / rows.length) * 100}%` }}
                      ></div>
                    </div>
                  </div>
                );
              })}
            </div>
          </>
        )}
      </Loaded>
    </section>
  );
}

/** What this user can do next in the chosen project. */
function Pending({ issues, actions, tests, flags }) {
  const { user, can } = useUser();
  const { project, label } = useProject();
  const many = (name) => label(name, "many");

  // A Business User has no project to choose, and sees everything they have.
  const here = (row) => !project || row.project_id === project.id;
  const ownIssues = issues.filter(here);
  const issueIds = new Set(ownIssues.map((issue) => issue.id));
  const ownActions = actions.filter((action) => issueIds.has(action.issue_id));
  const ownTests = tests.filter(here);
  const testIds = new Set(ownTests.map((test) => test.id));

  const mine = ownActions.filter((a) => a.status === "open" && a.owner_id === user.id);
  const late = mine.filter(isLate).length;
  const fixes = ownActions.filter((a) => a.status === "submitted" && a.submitted_by_id !== user.id);
  const withAction = new Set(ownActions.map((action) => action.issue_id));
  const noAction = ownIssues.filter((i) => i.status === "open" && !withAction.has(i.id));
  // Nobody can sign off their own test.
  const toSign = ownTests.filter((t) => t.finished && !t.signed && t.tester_id !== user.id);
  const openFlags = flags.filter((flag) => flag.status === "open" && testIds.has(flag.test_id));

  const items = [
    [can("submit", "action"), mine, `Your ${many("action").toLowerCase()}`, "to finish", "/actions", late && `${late} overdue`],
    [can("review", "action"), fixes, "Fixes", "waiting for your review", "/actions"],
    [can("sign_off", "controltest"), toSign, "Sign-offs", "waiting", "/signoffs"],
    [can("edit", "controltest"), ownTests.filter((t) => !t.finished), many("test"), "without a result", "/testing"],
    [can("edit", "flag"), openFlags, "Flags", "to confirm or reject", "/flags"],
    [can("create", "action"), noAction, many("issue"), `without ${many("action").toLowerCase()}`, "/issues"],
  ].filter(([allowed, rows]) => allowed && rows.length > 0);

  return (
    <section className="dashboard-card activity-card">
      <div className="section-heading">
        <div>
          <h2>Pending Activities</h2>
          <p>Tasks requiring your attention{project && ` in ${project.name}`}</p>
        </div>
      </div>

      {items.length === 0 ? (
        <p>Nothing is waiting for you.</p>
      ) : (
        <div className="activity-list">
          {items.map(([, rows, title, text, href, note]) => (
            <Link href={href} className="activity-item" key={title}>
              <div className="activity-indicator"></div>

              <div className="activity-details">
                <h3>{title}</h3>
                <p>
                  {rows.length} {text}
                </p>
              </div>

              <span className="activity-time">{note || "Open →"}</span>
            </Link>
          ))}
        </div>
      )}
    </section>
  );
}
