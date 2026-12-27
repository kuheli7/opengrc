"use client";

import { usePathname } from "next/navigation";

import { useProject, useUser } from "./Session";
import { navigation, pageName } from "./Sidebar";

export default function Topbar({ onMenuClick }) {
  const pathname = usePathname();

  const { user, logOut } = useUser();
  const { project, label } = useProject();

  const pages = navigation.flatMap((section) => section.items);
  const page = pages.find((p) => p.href !== "/" && `${pathname}/`.startsWith(`${p.href}/`));
  const name = `${user.first_name} ${user.last_name}`.trim() || user.username;
  const initials = name.split(" ").map((word) => word[0]).slice(0, 2).join("");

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
          {project?.name ?? "Workspace"} <span>/</span> {pageName(page ?? pages[0], label)}
        </div>
      </div>

      <div className="topbar-right">
        <button className="icon-button" aria-label="Notifications">
          ♧
          <span className="notification-dot"></span>
        </button>

        <div className="topbar-divider"></div>

        <div className="user-profile">
          <div className="user-avatar">{initials.toUpperCase()}</div>

          <div className="user-details">
            <span className="user-name">{name}</span>
            <span className="user-role">
              {user.role.replaceAll("_", " ")}, {user.organization.name}
            </span>
          </div>

          <button className="text-link" onClick={logOut}>
            Log out
          </button>
        </div>
      </div>
    </header>
  );
}
