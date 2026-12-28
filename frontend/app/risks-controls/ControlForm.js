"use client";

import {
  CustomFields,
  Form,
  MultiChoice,
  Text,
  Choice,
} from "../../components/Form";
import { useProject, useUser } from "../../components/Session";
import { api } from "../../lib/api";
import { useApi } from "../../lib/useApi";

export default function ControlForm({
  project,
  risks,
  initial,
  onSaved,
  onCancel,
}) {
  const { can } = useUser();

  const { data: users = [] } = useApi(
    can("view", "user") ? "/users" : null,
  );

  const ownerOptions = users.map((user) => {
    const name = [user.first_name, user.last_name]
      .filter(Boolean)
      .join(" ");

    return [user.id, name || user.username];
  });

  async function save(values) {
    const body = {
      ...values,
      risks: (values.risks ?? []).map(Number),
      owner_id: values.owner_id
        ? Number(values.owner_id)
        : null,
      custom: values.custom ?? initial?.custom ?? {},
    };

    const control = initial
      ? await api(`/controls/${initial.id}`, {
          method: "PATCH",
          body,
        })
      : await api("/controls", {
          method: "POST",
          body: {
            ...body,
            project_id: project.id,
          },
        });

    onSaved(control);
  }

  return (
    <Form
      save={save}
      button={initial ? "Save Changes" : "Create Control"}
      onCancel={onCancel}
    >
      <Text
        label="Control title"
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

      <MultiChoice
        label="Linked risks"
        name="risks"
        options={risks.map((risk) => [
          risk.id,
          risk.title,
        ])}
        selected={initial?.risks ?? []}
      />

      <Choice
        key={users.length}
        label="Control owner"
        name="owner_id"
        empty="Unassigned"
        options={ownerOptions}
        defaultValue={initial?.owner_id ?? ""}
      />

      <CustomFields
        settings={project?.settings}
        kind="control"
        values={initial?.custom ?? {}}
      />
    </Form>
  );
}