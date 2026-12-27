"use client";

import Link from "next/link";
import { useState } from "react";

import { Form, Text } from "../../components/Form";
import { useUser } from "../../components/Session";
import { api } from "../../lib/api";
import ActionForm from "./ActionForm";

const STATUS = {
  open: ["Open", "in-progress"],
  submitted: ["Waiting for review", "under-review"],
  done: ["Done", "completed"],
};

/** One action, with the buttons for its next step. issueTitle is for lists with many issues. */
export default function ActionItem({ action, issueTitle, nameOf, onChange }) {
  const { can } = useUser();
  const [step, setStep] = useState(""); // which form is open: "edit", "submit" or "reject"
  const [text, color] = STATUS[action.status];
  const close = () => setStep("");

  async function send(path, body) {
    await api(`/actions/${action.id}/${path}`, { method: "POST", body });
    close();
    onChange();
  }

  return (
    <li className="border-b border-[var(--border)] py-5 last:border-none">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h3 className="font-semibold">
            <span className="text-[var(--text-muted)]">A{action.id}</span> {action.title}
          </h3>
          <p className="mt-1 text-sm text-[var(--text-secondary)]">
            {nameOf(action.owner_id)}, due <DueDate action={action} />
            {issueTitle && (
              <>
                {" · "}
                <Link href={`/issues/${action.issue_id}`} className="text-link">
                  I{action.issue_id} {issueTitle}
                </Link>
              </>
            )}
          </p>
        </div>
        <span className={`status-badge ${color}`}>{text}</span>
      </div>

      {action.description && <p className="mt-3 whitespace-pre-line">{action.description}</p>}

      {action.fix_note && (
        <dl className="mt-3 grid gap-2 border-l-2 border-[var(--border)] pl-4">
          <Detail title={`Fix by ${nameOf(action.submitted_by_id)}`}>{action.fix_note}</Detail>
          {action.fix_proof && <Detail title="Proof">{action.fix_proof}</Detail>}
          {action.rejected_reason && action.status === "open" && (
            <Detail title="Sent back because">{action.rejected_reason}</Detail>
          )}
        </dl>
      )}

      <div className="mt-4 max-w-2xl empty:hidden">
        {!step && action.status === "open" && (
          <div className="flex gap-5">
            {can("submit", "action") && (
              <button className="text-link" onClick={() => setStep("submit")}>
                Submit the fix
              </button>
            )}
            {can("edit", "action") && (
              <button className="text-link" onClick={() => setStep("edit")}>
                Edit
              </button>
            )}
          </div>
        )}

        {!step && action.status === "submitted" && can("review", "action") && (
          <Review action={action} send={send} onReject={() => setStep("reject")} />
        )}

        {step === "edit" && (
          <ActionForm
            action={action}
            onCancel={close}
            onSaved={() => {
              close();
              onChange();
            }}
          />
        )}

        {step === "submit" && (
          <Form
            button="Submit the fix"
            save={(values) => send("submit", values)}
            onCancel={close}
          >
            <Text long label="What did you do?" name="note" required />
            <Text
              long
              label="Proof"
              hint="copy in the record, log or message that shows it is done"
              name="proof"
            />
          </Form>
        )}

        {step === "reject" && (
          <Form
            button="Send it back"
            save={(values) => send("review", { accept: false, ...values })}
            onCancel={close}
          >
            <Text long label="What is still missing?" name="reason" required />
          </Form>
        )}
      </div>
    </li>
  );
}

function Review({ action, send, onReject }) {
  const { user } = useUser();
  if (action.submitted_by_id === user.id) {
    return (
      <p className="text-sm text-[var(--text-secondary)]">Someone else has to review your fix.</p>
    );
  }
  return (
    <Form button="Accept the fix" save={() => send("review", { accept: true })}>
      <button type="button" className="text-link self-start" onClick={onReject}>
        Send it back
      </button>
    </Form>
  );
}

function Detail({ title, children }) {
  return (
    <div>
      <dt className="text-sm text-[var(--text-muted)]">{title}</dt>
      <dd className="whitespace-pre-line">{children}</dd>
    </div>
  );
}

/** Still open after the end of its due date. */
export function isLate(action) {
  return action.status === "open" && new Date(`${action.due_date}T23:59:59`) < new Date();
}

function DueDate({ action }) {
  const due = new Date(`${action.due_date}T23:59:59`);
  const text = due.toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" });
  return isLate(action) ? <strong className="text-[var(--high)]">{text} (overdue)</strong> : text;
}
