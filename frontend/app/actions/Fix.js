"use client";

import { useState } from "react";

import { Form, Text } from "../../components/Form";
import { useUser } from "../../components/Session";
import { api } from "../../lib/api";

// The ! is needed because globals.css sets the font of every button.
const OUTLINE = "rounded-[7px] border px-[18px] py-[11px] text-sm! font-bold! disabled:opacity-50";
const ACCENT = `${OUTLINE} border-[var(--accent)] text-[var(--accent)] enabled:hover:bg-[var(--accent-soft)]`;
const GREY = `${OUTLINE} border-[var(--text-muted)] text-[var(--text-secondary)] enabled:hover:bg-[var(--bg-hover)]`;

/** A fix with its proof. Who may review it can ask the AI first, and then decides. */
export default function Fix({ action, nameOf, send }) {
  const { user, can } = useUser();
  const [check, setCheck] = useState(null); // what the AI said about the proof
  const [rejecting, setRejecting] = useState(false);
  const waiting = action.status === "submitted" && can("review", "action");

  async function decide(accept, values) {
    await send("review", { accept, ...values });
    if (!check) return;
    // For the AI run log: did the person agree with the AI? The decision is already saved, so a
    // problem here must not stop anyone.
    const agreed = accept === (check.verdict === "accept");
    api(`/ai/drafts/${check.id}/review`, { method: "POST", body: { accept: agreed } }).catch(
      () => {},
    );
  }

  return (
    <>
      <dl className="mt-3 grid gap-2 border-l-2 border-[var(--border)] pl-4">
        <Detail title={`Fix by ${nameOf(action.submitted_by_id)}`}>{action.fix_note}</Detail>
        {action.fix_proof && (
          <Detail title="Proof">
            {check ? <Marked text={action.fix_proof} check={check} /> : action.fix_proof}
          </Detail>
        )}
        {action.rejected_reason && action.status === "open" && (
          <Detail title="Sent back because">{action.rejected_reason}</Detail>
        )}
      </dl>

      {waiting && action.submitted_by_id === user.id && (
        <p className="mt-4 text-sm text-[var(--text-secondary)]">
          Someone else has to review your fix.
        </p>
      )}

      {waiting && action.submitted_by_id !== user.id && (
        <div className="mt-4 grid gap-5">
          {action.fix_proof && <AiCheck action={action} check={check} onChecked={setCheck} />}
          {rejecting ? (
            <div className="max-w-2xl">
              <Form
                button="Send it back"
                save={(values) => decide(false, values)}
                onCancel={() => setRejecting(false)}
              >
                <Text long label="What is still missing?" name="reason" required />
              </Form>
            </div>
          ) : (
            <Decision
              doubt={check?.verdict === "reject"}
              onAccept={() => decide(true)}
              onReject={() => setRejecting(true)}
            />
          )}
        </div>
      )}
    </>
  );
}

/** The button that asks the AI, and then its answer in the same place. */
function AiCheck({ action, check, onChecked }) {
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState("");

  async function ask() {
    setBusy(true);
    setProblem("");
    try {
      const { id, output, error } = await api(`/actions/${action.id}/fix-check`, {
        method: "POST",
      });
      if (!output) throw new Error(error);
      onChecked({ id, ...output });
    } catch (error) {
      setProblem(error.message);
    }
    setBusy(false);
  }

  const enough = check?.verdict === "accept";
  return (
    <div>
      {!check && (
        <button type="button" className={ACCENT} disabled={busy} onClick={ask}>
          {busy ? "Checking the proof…" : "Check with AI"}
        </button>
      )}
      <div role="status">
        {check && (
          <div
            className={`border-l-4 bg-[var(--bg-hover)] px-4 py-2.5 ${enough ? "border-[var(--accent)]" : "border-[var(--medium)]"}`}
          >
            <p className="font-semibold">
              AI check: the proof {enough ? "looks like enough" : "is not enough yet"}.
            </p>
            <p className="mt-1 text-[var(--text-secondary)]">{check.reason}</p>
          </div>
        )}
        {problem && (
          <div className="mt-4 border-l-4 border-[var(--medium)] px-4 py-1">
            <p>The AI could not check the proof. You can decide without it.</p>
            <p className="mt-1 text-sm text-[var(--text-muted)]">{problem}</p>
          </div>
        )}
      </div>
    </div>
  );
}

/** The two buttons. If the AI doubts the proof, "Send it back" comes first. */
function Decision({ doubt, onAccept, onReject }) {
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState("");

  async function accept() {
    setBusy(true);
    setProblem("");
    try {
      await onAccept();
    } catch (error) {
      setProblem(error.message);
    }
    setBusy(false);
  }

  const buttons = [
    <button
      key="accept"
      type="button"
      className={doubt ? GREY : "primary-button"}
      disabled={busy}
      onClick={accept}
    >
      {busy ? "Saving…" : "Accept the fix"}
    </button>,
    <button key="reject" type="button" className={ACCENT} disabled={busy} onClick={onReject}>
      Send it back
    </button>,
  ];
  return (
    <div>
      {problem && (
        <p role="alert" className="mb-4 text-[var(--high)]">
          {problem}
        </p>
      )}
      <div className="flex flex-wrap gap-4">{doubt ? buttons.reverse() : buttons}</div>
    </div>
  );
}

/** The proof, with the parts that the AI quoted marked. */
function Marked({ text, check }) {
  const color = check.verdict === "accept" ? "bg-[var(--accent)]/30" : "bg-[var(--medium)]/30";
  const places = check.quotes
    .map((quote) => ({ start: text.indexOf(quote), end: text.indexOf(quote) + quote.length }))
    .filter(({ start }) => start >= 0)
    .sort((a, b) => a.start - b.start);

  const parts = [];
  let done = 0;
  for (const { start, end } of places) {
    if (end <= done) continue; // two quotes can overlap
    const from = Math.max(start, done);
    parts.push(
      text.slice(done, from),
      <mark key={from} className={`rounded box-decoration-clone px-0.5 text-inherit ${color}`}>
        {text.slice(from, end)}
      </mark>,
    );
    done = end;
  }
  return [...parts, text.slice(done)];
}

function Detail({ title, children }) {
  return (
    <div>
      <dt className="text-sm text-[var(--text-muted)]">{title}</dt>
      <dd className="whitespace-pre-line [overflow-wrap:anywhere]">{children}</dd>
    </div>
  );
}
