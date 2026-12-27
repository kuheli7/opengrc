import Link from "next/link";

import DashboardLayout from "../components/DashboardLayout";

const stats = [
  { label: "Total Projects", value: "12", change: "+2 this month", icon: "▣" },
  { label: "Open Issues", value: "08", change: "Needs attention", icon: "⚠" },
  { label: "Completed Audits", value: "04", change: "This quarter", icon: "✓" },
  { label: "Pending Sign-offs", value: "06", change: "Awaiting review", icon: "◷" },
];

const projects = [
  { name: "Financial Process Audit", type: "Financial", status: "In Progress", progress: 72 },
  { name: "IT Security Audit", type: "IT & Security", status: "Under Review", progress: 48 },
  { name: "Vendor Compliance Review", type: "Compliance", status: "Completed", progress: 100 },
];

const risks = [
  { name: "High", count: 5, color: "high" },
  { name: "Medium", count: 8, color: "medium" },
  { name: "Low", count: 12, color: "low" },
];

const totalRisks = risks.reduce((total, risk) => total + risk.count, 0);

const activities = [
  { title: "Control Testing", description: "3 tests awaiting completion", time: "Today" },
  { title: "Evidence Review", description: "5 documents pending review", time: "Today" },
  { title: "Audit Sign-off", description: "2 approvals required", time: "Yesterday" },
];

export default function Home() {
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

        <button className="primary-button">
          + New Project
        </button>
      </div>

      {/* Statistics */}
      <div className="stats-grid">
        {stats.map((stat) => (
          <div className="dashboard-card stat-card" key={stat.label}>
            <div className="stat-top">
              <span className="stat-label">{stat.label}</span>
              <span className="stat-icon">{stat.icon}</span>
            </div>

            <h2 className="stat-value">{stat.value}</h2>
            <p className="stat-change">{stat.change}</p>
          </div>
        ))}
      </div>

      {/* Projects */}
      <div className="dashboard-grid">
        <section className="dashboard-card projects-card">
          <div className="section-heading">
            <div>
              <h2>Recent Projects</h2>
              <p>Your latest audit engagements</p>
            </div>
            <Link href="/projects" className="text-link">View all →</Link>
          </div>

          <div className="table-wrapper">
            <table className="projects-table">
              <thead>
                <tr>
                  <th>PROJECT NAME</th>
                  <th>TYPE</th>
                  <th>STATUS</th>
                  <th>PROGRESS</th>
                </tr>
              </thead>

              <tbody>
                {projects.map((project) => (
                  <tr key={project.name}>
                    <td className="project-name">{project.name}</td>
                    <td>{project.type}</td>
                    <td>
                      <span className={`status-badge ${project.status.toLowerCase().replaceAll(" ", "-")}`}>
                        {project.status}
                      </span>
                    </td>
                    <td>
                      <div className="progress-container">
                        <div className="progress-track">
                          <div
                            className="progress-fill"
                            style={{ width: `${project.progress}%` }}
                          ></div>
                        </div>
                        <span>{project.progress}%</span>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        {/* Risk Overview */}
        <section className="dashboard-card risk-card">
          <div className="section-heading">
            <div>
              <h2>Risk Overview</h2>
              <p>Risk distribution by rating</p>
            </div>
          </div>

          <div className="risk-total">
            <strong>{totalRisks}</strong>
            <span>Total identified risks</span>
          </div>

          <div className="risk-list">
            {risks.map((risk) => (
              <div className="risk-item" key={risk.name}>
                <div className="risk-info">
                  <span>{risk.name} Risk</span>
                  <strong>{risk.count}</strong>
                </div>

                <div className="risk-track">
                  <div
                    className={`risk-fill ${risk.color}`}
                    style={{ width: `${(risk.count / totalRisks) * 100}%` }}
                  ></div>
                </div>
              </div>
            ))}
          </div>
        </section>
      </div>

      {/* Pending Activities */}
      <section className="dashboard-card activity-card">
        <div className="section-heading">
          <div>
            <h2>Pending Activities</h2>
            <p>Tasks requiring your attention</p>
          </div>
        </div>

        <div className="activity-list">
          {activities.map((activity) => (
            <div className="activity-item" key={activity.title}>
              <div className="activity-indicator"></div>

              <div className="activity-details">
                <h3>{activity.title}</h3>
                <p>{activity.description}</p>
              </div>

              <span className="activity-time">{activity.time}</span>
            </div>
          ))}
        </div>
      </section>
    </DashboardLayout>
  );
}