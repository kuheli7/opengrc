"use client";

import { usePathname } from "next/navigation";

import { useProject } from "./Session";
import { navigation, pageName } from "./Sidebar";
import UserMenu from "./UserMenu";

export default function Topbar({ onMenuClick }) {
  const pathname = usePathname();

  const { project, label } = useProject();

  const pages = navigation.flatMap((section) => section.items);
  const page = pages.find((p) => p.href !== "/" && `${pathname}/`.startsWith(`${p.href}/`));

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

      <UserMenu />
    </header>
  );
}
