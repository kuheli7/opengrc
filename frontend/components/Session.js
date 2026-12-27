"use client";

import { usePathname } from "next/navigation";
import { createContext, useContext, useState } from "react";

import { api } from "../lib/api";
import { useApi } from "../lib/useApi";

const SessionContext = createContext(null);

// Used when there is no project yet. A project has its own copy of these.
const DEFAULT_LABELS = {
  project: { one: "Project", many: "Projects" },
  objective: { one: "Objective", many: "Objectives" },
  risk: { one: "Risk", many: "Risks" },
  control: { one: "Control", many: "Controls" },
  test: { one: "Control test", many: "Control tests" },
  sample: { one: "Sample", many: "Samples" },
  issue: { one: "Issue", many: "Issues" },
  action: { one: "Action", many: "Actions" },
};

/** const { user, can, logOut } = useUser();
 *
 * can("create", "risk") tells you whether to show a button. Django checks it again.
 */
export function useUser() {
  return useContext(SessionContext).user;
}

/** const { project, label, inProject } = useProject();
 *
 * project is the one chosen in the sidebar, or null if there are none.
 * label("risk", "many") is the project's own word for risks.
 * inProject("/risks") is the address of the risks in this project, for useApi.
 */
export function useProject() {
  return useContext(SessionContext).project;
}

/** Every page except the login page waits here until we know who is logged in. */
export default function Session({ children }) {
  return usePathname() === "/login" ? children : <LoggedIn>{children}</LoggedIn>;
}

function LoggedIn({ children }) {
  const me = useApi("/auth/me");
  const user = me.data;
  const can = (action, model) => user?.permissions[model]?.includes(action) ?? false;
  const list = useApi(can("view", "project") ? "/projects" : null);
  // A Business User cannot open projects, so their issues say which words the project uses.
  const issues = useApi(!can("view", "project") && can("view", "issue") ? "/issues" : null);
  const [chosen, setChosen] = useState(savedProject);

  if (me.error || list.error) {
    return (
      <Message text={(me.error ?? list.error).message}>
        <button className="primary-button" onClick={me.error ? me.reload : list.reload}>
          Try again
        </button>
      </Message>
    );
  }
  if (me.loading || list.loading || issues.loading) return <Message text="Loading…" />;
  if (!user.organization) {
    return (
      <Message text="Your account is not in an organization yet. Ask your admin to add you.">
        <button className="primary-button" onClick={logOut}>
          Log out
        </button>
      </Message>
    );
  }

  const projects = list.data ?? [];
  const project = projects.find((p) => p.id === chosen) ?? projects[0] ?? null;
  const labels = project?.settings.labels ?? issues.data?.[0]?.labels ?? DEFAULT_LABELS;

  function inProject(path) {
    if (project) return `${path}?project=${project.id}`;
    return can("view", "project") ? null : path;
  }

  function choose(id) {
    localStorage.setItem("project", id);
    setChosen(id);
  }

  const session = {
    user: { user, can, logOut },
    project: {
      project,
      projects,
      choose,
      inProject,
      label: (name, form = "one") => labels[name][form],
      reloadProjects: list.reload,
    },
  };
  return <SessionContext value={session}>{children}</SessionContext>;
}

function savedProject() {
  return typeof window === "undefined" ? null : Number(localStorage.getItem("project"));
}

async function logOut() {
  await api("/auth/logout", { method: "POST" });
  // A full page load, so nothing of this user stays in memory.
  window.location.replace("/login");
}

function Message({ text, children }) {
  return (
    <div className="message-page">
      <p>{text}</p>
      {children}
    </div>
  );
}
