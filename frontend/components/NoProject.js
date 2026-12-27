"use client";

import { useProject, useUser } from "./Session";

/** What a page about one project shows when there is none to choose. */
export default function NoProject() {
  const { can } = useUser();
  const { label } = useProject();
  if (!can("view", "project")) return <p>Only the audit team can see this page.</p>;
  return <p>No {label("project", "many").toLowerCase()} yet.</p>;
}
