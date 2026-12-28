"use client";

import { useState } from "react";

import { DraftBar, useDraft } from "../../components/AiDraft";
import { Choice, CustomFields, Form, Text } from "../../components/Form";
import { useProject, useUser } from "../../components/Session";
import { api } from "../../lib/api";
import { useApi } from "../../lib/useApi";

export const PARTS = [
  ["condition", "Condition", "what we found"],
  ["criteria", "Criteria", "what should happen"],
  ["cause", "Cause", "why it happened"],
  ["effect", "Effect", "why it matters"],
  ["recommendation", "Recommendation", "what to do about it"],
];

/** Adds an issue, or edits the one you give it. The AI can draft a new one from a failed test. */
export default function IssueForm({ issue, onSaved, onCancel }) {
  const { project, label } = useProject();
  const named = useTestNames();
  const [testId, setTestId] = useState(issue?.test_id ?? "");
  const ai = useDraft();

  const failed = named.some((test) => test.id === Number(testId) && test.result === "failed");
  const tests = named.map((test) => [test.id, test.name]);
  // Keep the link even if the tests did not load.
  if (issue?.test_id && !tests.some(([id]) => id === issue.test_id)) {
    tests.push([issue.test_id, "The current one"]);
  }

  async function save(body) {
    const saved = issue
      ? await api(`/issues/${issue.id}`, { method: "PATCH", body })
      : await api("/issues", { method: "POST", body: { ...body, project_id: project.id } });
    await ai.saved(body);
    onSaved(saved);
  }

  function cancel() {
    ai.reject();
    onCancel();
  }

  const testChoice = (
    <Choice
      // The list arrives later, so start again with the right one chosen.
      key={tests.length}
      label={label("test")}
      name="test_id"
      empty="Not from a test"
      options={tests}
      defaultValue={testId}
      onChange={(event) => setTestId(event.target.value)}
      // A draft is about one test, so the two stay together.
      disabled={ai.writing || Boolean(ai.draft)}
    />
  );

  return (
    <Form save={save} onCancel={cancel}>
      {issue ? (
        testChoice
      ) : (
        <DraftBar
          ai={ai}
          path={failed ? `/tests/${testId}/issue-draft` : null}
          hint={`Choose a failed ${label("test").toLowerCase()} to get an AI draft.`}
        >
          {testChoice}
        </DraftBar>
      )}

      <div className="grid gap-4 sm:grid-cols-[2fr_1fr]">
        <Text label="Title" name="title" required maxLength={200} defaultValue={issue?.title} />
        <Choice
          label="Severity"
          name="severity"
          required
          empty="Choose"
          options={project.settings.severities.map((s) => [s, s])}
          defaultValue={issue?.severity ?? ""}
        />
      </div>

      {PARTS.map(([name, title, hint]) => (
        <Text key={name} long label={title} hint={hint} name={name} defaultValue={issue?.[name]} />
      ))}

      <CustomFields settings={project.settings} kind="issue" values={issue?.custom} />
    </Form>
  );
}

/** This project's tests, named after their control: "Invoice match, Initial testing (failed)". */
export function useTestNames() {
  const { inProject } = useProject();
  const { can } = useUser();
  const { data: tests = [] } = useApi(can("view", "controltest") ? inProject("/tests") : null);
  const { data: controls = [] } = useApi(can("view", "control") ? inProject("/controls") : null);
  return tests.map((test) => {
    const control = controls.find((c) => c.id === test.control_id);
    const result = test.result.replace("_", " ");
    return { ...test, name: `${control?.title ?? ""}, ${test.round} (${result})` };
  });
}
