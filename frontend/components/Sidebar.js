"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const navigation = [
  {
    title: "WORKSPACE",
    items: [
      { name: "Dashboard", href: "/", icon: "◈" },
    ],
  },
  {
    title: "AUDIT MANAGEMENT",
    items: [
      { name: "Projects", href: "/projects", icon: "▣" },
      { name: "Objectives", href: "/objectives", icon: "◎" },
      { name: "Risks & Controls", href: "/risks-controls", icon: "◇" },
      { name: "Control Testing", href: "/testing", icon: "▤" },
      { name: "Sign-offs", href: "/signoffs", icon: "✓" },
    ],
  },
  {
    title: "REVIEW & ACTIONS",
    items: [
      { name: "Evidence", href: "/evidence", icon: "▧" },
      { name: "Flags", href: "/flags", icon: "⚑" },
      { name: "Issues", href: "/issues", icon: "⚠" },
      { name: "Actions", href: "/actions", icon: "↗" },
    ],
  },
  {
    title: "CONFIGURATION",
    items: [
      { name: "Settings", href: "/settings", icon: "⚙" },
    ],
  },
];

export default function Sidebar({ isOpen, onClose }) {
  const pathname = usePathname();

  return (
    <aside className={`sidebar ${isOpen ? "sidebar-open" : ""}`}>
      <div className="brand">
        open<span>GRC</span>
      </div>

      <nav className="sidebar-navigation">
        {navigation.map((section) => (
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
                  key={item.name}
                  onClick={onClose}
                  className={`nav-link ${isActive ? "active" : ""}`}
                >
                  <span className="nav-icon">{item.icon}</span>
                  <span>{item.name}</span>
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