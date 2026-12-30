"use client";

import { Choice, Form, Text } from "../../components/Form";
import { api } from "../../lib/api";
import { fullName, usePeople } from "../../lib/usePeople";

/** Adds an action to an issue, or edits the one you give it. */
export default function ActionForm({ action, issueId, onSaved, onCancel }) {
  const { people } = usePeople();

  async function save(body) {
    if (action) await api(`/actions/${action.id}`, { method: "PATCH", body });
    else await api("/actions", { method: "POST", body: { ...body, issue_id: issueId } });
    onSaved();
  }

  return (
    <Form save={save} onCancel={onCancel}>
      <Text
        label="What has to be done?"
        name="title"
        required
        maxLength={200}
        defaultValue={action?.title}
      />
      <Text long label="Details" name="description" defaultValue={action?.description} />
      <div className="grid gap-4 sm:grid-cols-2">
        <Choice
          // The list arrives later, so start again with the right one chosen.
          key={people.length}
          label="Who will do it?"
          name="owner_id"
          required
          empty="Choose"
          options={people
            .filter((person) => person.role !== "viewer")
            .map((person) => [person.id, fullName(person)])}
          defaultValue={action?.owner_id ?? ""}
        />
        <Text
          label="Due date"
          name="due_date"
          type="date"
          required
          defaultValue={action?.due_date}
        />
      </div>
    </Form>
  );
}
