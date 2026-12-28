"use client";

import { Choice, Form, Text } from "../../components/Form";
import { useProject, useUser } from "../../components/Session";
import { api } from "../../lib/api";
import { useApi } from "../../lib/useApi";

export default function TestForm({ test, onSaved, onCancel }) {
  const { project, inProject } = useProject();
  const { can } = useUser();

  const { data: controls = [] } = useApi(
    can("view", "control") ? inProject("/controls") : null,
  );

  const { data: users = [] } = useApi(
    can("view", "user") ? "/users" : null,
  );

  const controlOptions = controls.map((control) => [
    control.id,
    control.title,
  ]);

  const testerOptions = users.map((user) => {
    const name = [user.first_name, user.last_name].filter(Boolean).join(" ");
    return [user.id, name || user.username];
  });

  async function save(values) {
    const body = {
      ...values,
      control_id: Number(values.control_id),
      tester_id: values.tester_id ? Number(values.tester_id) : null,
      attributes: values.attributes
        .split("\n")
        .map((item) => item.trim())
        .filter(Boolean),
    };

    const saved = test
      ? await api(`/tests/${test.id}`, { method: "PATCH", body })
      : await api("/tests", { method: "POST", body });

    onSaved(saved);
  }

  return (
    <Form save={save} onCancel={onCancel}>
      <Choice
        key={controlOptions.length}
        label="Control"
        name="control_id"
        required
        empty="Choose a control"
        options={controlOptions}
        defaultValue={test?.control_id ?? ""}
      />

      <Choice
        label="Testing round"
        name="round"
        required
        empty="Choose a round"
        options={(project?.settings.rounds ?? []).map((round) => [
          round,
          round,
        ])}
        defaultValue={test?.round ?? ""}
      />

      <Choice
        key={testerOptions.length}
        label="Assigned tester"
        name="tester_id"
        empty="Unassigned"
        options={testerOptions}
        defaultValue={test?.tester_id ?? ""}
      />

      <Text
        label="Testing steps"
        name="steps"
        long
        defaultValue={test?.steps ?? ""}
        hint="Describe how the control should be tested."
      />

      <Text
        label="Attributes to check"
        name="attributes"
        long
        defaultValue={(test?.attributes ?? []).join("\n")}
        hint="Enter one attribute per line."
      />

      <Choice
        label="Result"
        name="result"
        required
        options={[
          ["not_concluded", "Not concluded"],
          ["passed", "Passed"],
          ["failed", "Failed"],
        ]}
        defaultValue={test?.result ?? "not_concluded"}
      />

      <Text
        label="Conclusion"
        name="conclusion"
        long
        defaultValue={test?.conclusion ?? ""}
        hint="Required when the result is Passed or Failed."
      />

      <Text
        label="Reason if no issue was raised"
        name="no_issue_reason"
        long
        defaultValue={test?.no_issue_reason ?? ""}
        hint="Required for a failed test when no issue has been raised."
      />
    </Form>
  );
}
