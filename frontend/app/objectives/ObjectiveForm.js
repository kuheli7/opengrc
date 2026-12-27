"use client";

import { Form, Text } from "../../components/Form";
import { api } from "../../lib/api";

export default function ObjectiveForm({ projectId, onSaved, onCancel }) {
  async function save(body) {
    const objective = await api("/objectives", {
      method: "POST",
      body: {
        ...body,
        project_id: projectId,
      },
    });

    onSaved(objective);
  }

  return (
    <Form save={save} button="Create Objective" onCancel={onCancel}>
      <Text
        label="Objective title"
        name="title"
        required
        maxLength={200}
      />

      <Text
        label="Description"
        name="description"
        long
      />
    </Form>
  );
}