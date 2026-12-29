"use client";

import { useState } from "react";

import { Choice, CustomFields, Form, Text } from "../../components/Form";
import { api } from "../../lib/api";
import { useApi } from "../../lib/useApi";

const STATUSES = [
  ["planning", "Planning"],
  ["testing", "Testing"],
  ["reporting", "Reporting"],
  ["closed", "Closed"],
];

export default function ProjectForm({ initial, onSaved, onCancel }) {
  const { data: types = [] } = useApi("/project-types");

  const [typeId, setTypeId] = useState(
    initial ? String(initial.project_type_id) : "",
  );

  const selectedType = types.find(
    (type) => String(type.id) === typeId,
  );

  async function save(body) {
    const project = initial
      ? await api(`/projects/${initial.id}`, {
          method: "PATCH",
          body,
        })
      : await api("/projects", {
          method: "POST",
          body,
        });

    onSaved(project);
  }

  return (
    <Form
      save={save}
      button={initial ? "Save Changes" : "Create Project"}
      onCancel={onCancel}
    >
      <Text
        label="Project name"
        name="name"
        required
        maxLength={200}
        defaultValue={initial?.name ?? ""}
      />

      <Text
        label="Description"
        name="description"
        long
        defaultValue={initial?.description ?? ""}
      />

      <Choice
        key={types.length}
        label="Project type"
        name="project_type_id"
        required
        empty="Choose a project type"
        options={types.map((type) => [
          type.id,
          type.name,
        ])}
        defaultValue={initial?.project_type_id ?? ""}
        onChange={(event) => setTypeId(event.target.value)}
      />

      <Choice
        label="Status"
        name="status"
        options={STATUSES}
        defaultValue={initial?.status ?? "planning"}
      />

      <div className="grid gap-4 sm:grid-cols-2">
        <Text
          label="Start date"
          name="start_date"
          type="date"
          defaultValue={initial?.start_date ?? ""}
        />

        <Text
          label="End date"
          name="end_date"
          type="date"
          defaultValue={initial?.end_date ?? ""}
        />

        <Text
          label="Check date"
          name="check_date"
          type="date"
          defaultValue={initial?.check_date ?? ""}
        />
      </div>

      <Text
        label="Overview"
        name="summary_overview"
        long
        defaultValue={initial?.summary_overview ?? ""}
      />

      <Text
        label="Main issues"
        name="summary_main_issues"
        long
        defaultValue={initial?.summary_main_issues ?? ""}
      />

      <Text
        label="Next steps"
        name="summary_next_steps"
        long
        defaultValue={initial?.summary_next_steps ?? ""}
      />

      {selectedType && (
        <section className="flex flex-col gap-4 rounded-lg border border-[var(--border)] p-4">
          <h3 className="font-semibold">
            Additional project details
          </h3>

          <CustomFields
            key={selectedType.id}
            settings={initial?.settings ?? selectedType.settings}
            kind="project"
            values={initial?.custom ?? {}}
          />
        </section>
      )}
    </Form>
  );
}