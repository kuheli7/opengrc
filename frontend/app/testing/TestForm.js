"use client";

import { useState } from "react";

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

  const { data: risks = [] } = useApi(
    can("view", "risk") ? inProject("/risks") : null,
  );

  const { data: users = [] } = useApi(
    can("view", "user") ? "/users" : null,
  );

  const [selectedControl, setSelectedControl] = useState(
    test?.control_id ? String(test.control_id) : "",
  );

  const [draft, setDraft] = useState(null);
  const [draftSteps, setDraftSteps] = useState("");
  const [draftAttributes, setDraftAttributes] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const controlOptions = controls.map((control) => [
    control.id,
    control.title,
  ]);

  const testerOptions = users.map((user) => {
    const name = [user.first_name, user.last_name]
      .filter(Boolean)
      .join(" ");

    return [user.id, name || user.username];
  });

  async function save(values) {
    const { draft_steps, draft_attributes, ...formValues } = values;

    const body = {
      ...formValues,
      control_id: Number(formValues.control_id),
      tester_id: formValues.tester_id
        ? Number(formValues.tester_id)
        : null,
      attributes: formValues.attributes
        .split("\n")
        .map((item) => item.trim())
        .filter(Boolean),
    };

    const saved = test
      ? await api(`/tests/${test.id}`, {
          method: "PATCH",
          body,
        })
      : await api("/tests", {
          method: "POST",
          body,
        });

    onSaved(saved);
  }

  async function generateDraft() {
    setBusy(true);
    setError("");

    try {
      if (!selectedControl) {
        throw new Error("Please select a control first.");
      }

      const controlId = Number(selectedControl);

      const control = controls.find(
        (item) => Number(item.id) === controlId,
      );

      if (!control) {
        throw new Error(
          "Selected control could not be found. Please select it again.",
        );
      }

      const linkedRisks = risks.filter((risk) =>
        (control.risks ?? []).some(
          (riskId) => Number(riskId) === Number(risk.id),
        ),
      );

      const context = `
Project:
Name: ${project?.name ?? ""}
Description: ${project?.description ?? ""}

Control:
Title: ${control.title}
Description: ${control.description ?? ""}

Linked risks:
${
  linkedRisks.length
    ? linkedRisks
        .map(
          (risk) =>
            `Title: ${risk.title}\nDescription: ${risk.description}`,
        )
        .join("\n\n")
    : "No linked risk information available."
}
`;

      const reply = await api("/ai/drafts", {
        method: "POST",
        body: {
          feature: "test_step_drafter",
          inputs: { context },
        },
      });

      if (!reply.output) {
        throw new Error(
          reply.error || "Could not generate AI draft.",
        );
      }

      setDraft(reply);
      setDraftSteps(reply.output.steps);
      setDraftAttributes(reply.output.attributes.join("\n"));
    } catch (problem) {
      setError(problem.message);
    } finally {
      setBusy(false);
    }
  }

  async function acceptDraft() {
    setBusy(true);
    setError("");

    try {
      const attributes = draftAttributes
        .split("\n")
        .map((item) => item.trim())
        .filter(Boolean);

      if (!draftSteps.trim() || !attributes.length) {
        throw new Error(
          "Testing steps and at least one attribute are required.",
        );
      }

      if (new Set(attributes).size !== attributes.length) {
        throw new Error("Duplicate attributes are not allowed.");
      }

      await api(`/ai/drafts/${draft.id}/review`, {
        method: "POST",
        body: {
          accept: true,
          edited: {
            steps: draftSteps,
            attributes,
          },
        },
      });

      setDraft(null);
      setError("");

      // The accepted AI suggestions will be saved into the test form.
      // The user can still edit them before saving the test.
      setDraftSteps("");
      setDraftAttributes("");

      setAcceptedValues({
        steps: draftSteps,
        attributes: attributes.join("\n"),
      });
    } catch (problem) {
      setError(problem.message);
    } finally {
      setBusy(false);
    }
  }

  async function rejectDraft() {
    setBusy(true);
    setError("");

    try {
      await api(`/ai/drafts/${draft.id}/review`, {
        method: "POST",
        body: { accept: false },
      });

      setDraft(null);
      setDraftSteps("");
      setDraftAttributes("");
    } catch (problem) {
      setError(problem.message);
    } finally {
      setBusy(false);
    }
  }

  const [acceptedValues, setAcceptedValues] = useState({
    steps: test?.steps ?? "",
    attributes: (test?.attributes ?? []).join("\n"),
  });

  return (
    <Form save={save} onCancel={onCancel}>
      <Choice
        label="Control"
        name="control_id"
        required
        empty="Choose a control"
        options={controlOptions}
        value={selectedControl}
        onChange={(event) => setSelectedControl(event.target.value)}
      />

      {can("edit", "controltest") && (
        <div>
          <button
            type="button"
            className="primary-button"
            disabled={busy || draft !== null}
            onClick={generateDraft}
          >
            {busy ? "Generating..." : "✨ AI Draft Testing Steps"}
          </button>
        </div>
      )}

      {error && (
        <p role="alert" className="text-[var(--high)]">
          {error}
        </p>
      )}

      {draft && (
        <section className="rounded-lg border border-[var(--border)] p-4">
          <h3 className="mb-2 font-semibold">
            AI-generated testing suggestions
          </h3>

          <p className="mb-4 text-sm text-[var(--text-muted)]">
            Review and edit the suggestions before accepting them.
          </p>

          <Text
            label="Generated testing steps"
            name="draft_steps"
            long
            value={draftSteps}
            onChange={(event) => setDraftSteps(event.target.value)}
          />

          <Text
            label="Generated attributes"
            name="draft_attributes"
            long
            value={draftAttributes}
            onChange={(event) =>
              setDraftAttributes(event.target.value)
            }
            hint="One attribute per line."
          />

          <div className="mt-4 flex flex-wrap gap-4">
            <button
              type="button"
              className="primary-button"
              disabled={busy}
              onClick={acceptDraft}
            >
              Accept AI Draft
            </button>

            <button
              type="button"
              className="text-link"
              disabled={busy}
              onClick={rejectDraft}
            >
              Reject Draft
            </button>
          </div>
        </section>
      )}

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
        value={acceptedValues.steps}
        onChange={(event) =>
          setAcceptedValues((previous) => ({
            ...previous,
            steps: event.target.value,
          }))
        }
        hint="Describe how the control should be tested."
      />

      <Text
        label="Attributes to check"
        name="attributes"
        long
        value={acceptedValues.attributes}
        onChange={(event) =>
          setAcceptedValues((previous) => ({
            ...previous,
            attributes: event.target.value,
          }))
        }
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