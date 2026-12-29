"use client";

import { Form, Text } from "../../components/Form";
import { api } from "../../lib/api";

export default function ObjectiveForm({
  projectId,
  initial,
  onSaved,
  onCancel,
}) {
  async function save(body) {
    const objective = initial
      ? await api(`/objectives/${initial.id}`, {
          method: "PATCH",
          body,
        })
      : await api("/objectives", {
          method: "POST",
          body: {
            ...body,
            project_id: projectId,
          },
        });

    onSaved(objective);
  }

  return (
    <Form
      save={save}
      button={initial ? "Save Changes" : "Create Objective"}
      onCancel={onCancel}
    >
      <Text
        label="Objective title"
        name="title"
        required
        maxLength={200}
        defaultValue={initial?.title ?? ""}
      />

      <Text
        label="Description"
        name="description"
        long
        defaultValue={initial?.description ?? ""}
      />
    </Form>
  );
}