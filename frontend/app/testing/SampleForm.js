"use client";

import { Form, Text, Choice } from "../../components/Form";
import { api } from "../../lib/api";

export default function SampleForm({ sample, testId, onSaved, onCancel }) {
  async function save(values) {
    const body = {
      ...values,
      test_id: testId,
    };

    const saved = sample
      ? await api(`/samples/${sample.id}`, { method: "PATCH", body })
      : await api("/samples", { method: "POST", body });

    onSaved(saved);
  }

  return (
    <Form save={save} onCancel={onCancel}>
      <Text
        label="Sample reference"
        name="reference"
        required
        maxLength={100}
        defaultValue={sample?.reference ?? ""}
        hint="For example, Invoice INV-001."
      />

      <Text
        label="Description"
        name="description"
        long
        defaultValue={sample?.description ?? ""}
      />

      <Choice
        label="Result"
        name="result"
        required
        options={[
          ["not_tested", "Not tested"],
          ["passed", "Passed"],
          ["exception", "Exception"],
        ]}
        defaultValue={sample?.result ?? "not_tested"}
      />

      <Text
        label="Notes"
        name="notes"
        long
        defaultValue={sample?.notes ?? ""}
      />
    </Form>
  );
}