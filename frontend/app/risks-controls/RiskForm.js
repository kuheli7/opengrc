"use client";

import {
  Choice,
  CustomFields,
  Form,
  Text,
} from "../../components/Form";
import { api } from "../../lib/api";

export default function RiskForm({
  project,
  objectives,
  initial,
  onSaved,
  onCancel,
}) {
  async function save(values) {
    const body = {
      ...values,
      objective_id: Number(values.objective_id),
    };

    const risk = initial
      ? await api(`/risks/${initial.id}`, {
          method: "PATCH",
          body,
        })
      : await api("/risks", {
          method: "POST",
          body,
        });

    onSaved(risk);
  }

  return (
    <Form
      save={save}
      button={initial ? "Save Changes" : "Create Risk"}
      onCancel={onCancel}
    >
      <Text
        label="Risk title"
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

      <Choice
        label="Objective"
        name="objective_id"
        required
        empty="Choose an objective"
        defaultValue={initial?.objective_id ?? ""}
        options={objectives.map((objective) => [
          objective.id,
          objective.title,
        ])}
      />

      <Choice
        label="Risk rating"
        name="rating"
        required
        empty="Choose a rating"
        defaultValue={initial?.rating ?? ""}
        options={(project?.settings?.risk_ratings ?? []).map(
          (rating) => [rating, rating],
        )}
      />

      <CustomFields
        settings={project?.settings}
        kind="risk"
        values={initial?.custom}
      />
    </Form>
  );
}