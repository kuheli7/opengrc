"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { useProject, useUser } from "./Session";

// labels: the project's own words for this page. needs: hidden if the role cannot view it.
export const navigation = [
  {
    title: "WORKSPACE",
    items: [
      { name: "Dashboard", href: "/", icon: "◈" },
      { name: "Search", href: "/search", icon: "⌕" },
    ],
  },
  {
    title: "AUDIT MANAGEMENT",
    items: [
      { labels: ["project"], needs: "project", href: "/projects", icon: "▣" },
      { labels: ["objective"], needs: "objective", href: "/objectives", icon: "◎" },
      { labels: ["risk", "control"], needs: "risk", href: "/risks-controls", icon: "◇" },
      { labels: ["test"], needs: "controltest", href: "/testing", icon: "▤" },
      { name: "Sign-offs", needs: "signoff", href: "/signoffs", icon: "✓" },
    ],
  },
  {
    title: "REVIEW & ACTIONS",
    items: [
      { name: "Evidence", needs: "evidence", href: "/evidence", icon: "▧" },
      { name: "Flags", needs: "flag", href: "/flags", icon: "⚑" },
      { labels: ["issue"], needs: "issue", href: "/issues", icon: "⚠" },
      { labels: ["action"], needs: "action", href: "/actions", icon: "↗" },
    ],
  },
  {
    title: "REPORT",
    items: [
      { name: "Report", needs: "project", href: "/report", icon: "▥" },
      { name: "History", needs: "historyentry", href: "/history", icon: "◷" },
      { name: "AI run log", needs: "historyentry", href: "/ai-runs", icon: "✦" },
    ],
  },
  {
    title: "CONFIGURATION",
    items: [
      { name: "Settings", needs: "projecttype", href: "/settings", icon: "⚙" },
    ],
  },
];

export function pageName(item, label) {
  return item.name ?? item.labels.map((key) => label(key, "many")).join(" & ");
}

export default function Sidebar({ isOpen, onClose }) {
  const pathname = usePathname();
  const { can } = useUser();
  const { project, projects, choose, label } = useProject();
  const sections = navigation
    .map((section) => ({
      ...section,
      items: section.items.filter((item) => !item.needs || can("view", item.needs)),
    }))
    .filter((section) => section.items.length > 0);

  return (
    <aside className={`sidebar ${isOpen ? "sidebar-open" : ""}`}>
      <div className="brand">
        open<span>GRC</span>
      </div>

      {project && (
        <label className="project-picker">
          <span className="sidebar-label">{label("project").toUpperCase()}</span>
          <select value={project.id} onChange={(event) => choose(Number(event.target.value))}>
            {projects.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name}
              </option>
            ))}
          </select>
        </label>
      )}

      <nav className="sidebar-navigation">
        {sections.map((section) => (
          <div className="nav-section" key={section.title}>
            <p className="sidebar-label">{section.title}</p>

            {section.items.map((item) => {
              const isActive =
                pathname === item.href ||
                (item.href !== "/" &&
                  pathname.startsWith(`${item.href}/`));

              return (
                <Link
                  href={item.href}
                  key={item.href}
                  onClick={onClose}
                  className={`nav-link ${isActive ? "active" : ""}`}
                >
                  <span className="nav-icon">{item.icon}</span>
                  <span>{pageName(item, label)}</span>
                </Link>
              );
            })}
          </div>
        ))}
      </nav>

      <div className="sidebar-footer">
        <span className="status-indicator"></span>
        Audit workspace
      </div>
    </aside>
  );
}
