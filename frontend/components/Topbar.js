"use client";

import { usePathname } from "next/navigation";

const pageNames = {
  "/": "Dashboard",
  "/projects": "Projects",
  "/objectives": "Objectives",
  "/risks-controls": "Risks & Controls",
  "/testing": "Control Testing",
  "/signoffs": "Sign-offs",
  "/evidence": "Evidence",
  "/flags": "Flags",
  "/issues": "Issues",
  "/actions": "Actions",
  "/settings": "Settings",
};

export default function Topbar({ onMenuClick }) {
  const pathname = usePathname();

  const currentPage =
    pageNames[pathname] ||
    pageNames[
      Object.keys(pageNames)
        .filter((path) => path !== "/" && pathname.startsWith(`${path}/`))
        .sort((a, b) => b.length - a.length)[0]
    ] ||
    "Dashboard";

  return (
    <header className="topbar">
      <div className="topbar-left">
        <button
          className="menu-button"
          onClick={onMenuClick}
          aria-label="Open navigation menu"
        >
          ☰
        </button>

        <div className="breadcrumb">
          Workspace <span>/</span> {currentPage}
        </div>
      </div>

      <div className="topbar-right">
        <button className="icon-button" aria-label="Notifications">
          ♧
          <span className="notification-dot"></span>
        </button>

        <div className="topbar-divider"></div>

        <div className="user-profile">
          <div className="user-avatar">HM</div>

          <div className="user-details">
            <span className="user-name">Auditor</span>
            <span className="user-role">Audit Team</span>
          </div>

          <span className="profile-arrow">⌄</span>
        </div>
      </div>
    </header>
  );
}