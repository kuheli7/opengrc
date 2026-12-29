"use client";

import { useState } from "react";

import { api } from "../lib/api";

/** Fills a form with an AI draft. Nothing is saved until the person checks it and saves the form.
 *
 * const ai = useDraft();
 * <DraftBar ai={ai} path={`/tests/${test.id}/issue-draft`}>...</DraftBar>
 *
 * After the form is saved, call ai.saved(values). If the person cancels, call ai.reject().
 * Each part goes into the box with the same name. prefix is what the names of the boxes start with.
 */
export function useDraft(prefix = "") {
  const [writing, setWriting] = useState(false);
  const [problem, setProblem] = useState("");
  const [draft, setDraft] = useState(null);

  const boxOf = (form, part) => form.elements.namedItem(prefix + part);

  function read(form, parts) {
    return Object.fromEntries(parts.map((part) => [part, boxOf(form, part).value]));
  }

  function fill(form, texts) {
    for (const [part, text] of Object.entries(texts)) boxOf(form, part).value = text;
  }

  async function write(path, form) {
    setWriting(true);
    setProblem("");
    try {
      const { id, output, error } = await api(path, { method: "POST" });
      if (!output) throw new Error(error);
      // Some parts have no box, such as the number of samples tested.
      const parts = Object.keys(output).filter((part) => boxOf(form, part));
      const before = read(form, parts);
      fill(form, Object.fromEntries(parts.map((part) => [part, output[part]])));
      setDraft({ id, output, before, filled: read(form, parts) });
    } catch (error) {
      setProblem(error.message);
    }
    setWriting(false);
  }

  async function review(body) {
    setDraft(null);
    // The record is already saved or left alone, so a problem here must not stop the person.
    await api(`/ai/drafts/${draft.id}/review`, { method: "POST", body }).catch(() => {});
  }

  return {
    draft,
    writing,
    problem,
    write,
    saved(values) {
      if (!draft) return null;
      const parts = Object.keys(draft.filled);
      const changed = parts.filter((part) => values[prefix + part] !== draft.filled[part]);
      if (changed.length === 0) return review({ accept: true });
      const own = Object.fromEntries(changed.map((part) => [part, values[prefix + part]]));
      return review({ accept: true, edited: { ...draft.output, ...own } });
    },
    reject() {
      return draft && review({ accept: false });
    },
    undo(form) {
      fill(form, draft.before);
      return review({ accept: false });
    },
  };
}

/** The button that asks for a draft, next to its children, with what happened below it.
 * Without a path there is nothing to ask, and hint says why. */
export function DraftBar({ ai, path, hint, children }) {
  const { draft, writing, problem } = ai;
  const hadText = draft && Object.values(draft.before).some(Boolean);

  return (
    <div>
      <div className="flex flex-wrap items-end gap-4">
        <div className="min-w-0 flex-1 basis-64">{children}</div>
        <button
          type="button"
          disabled={!path || writing || Boolean(draft)}
          onClick={(event) => ai.write(path, event.currentTarget.form)}
          className="rounded-md border border-[var(--accent)] px-5 py-2.5 text-sm font-semibold text-[var(--accent)] enabled:hover:bg-[var(--accent-soft)] disabled:cursor-default disabled:opacity-50"
        >
          {writing ? "Writing a draft…" : "Write a draft with AI"}
        </button>
      </div>

      {!path && hint && <p className="mt-2 text-sm text-[var(--text-muted)]">{hint}</p>}

      <div role="status">
        {draft && (
          <div className="mt-4 flex flex-wrap items-center justify-between gap-x-5 gap-y-2 border-l-4 border-[var(--accent)] bg-[var(--accent-soft)] px-4 py-2.5">
            <p>AI draft. Check every part before you save.</p>
            <button
              type="button"
              className="text-link"
              onClick={(event) => ai.undo(event.currentTarget.form)}
            >
              {hadText ? "Go back to the old text" : "Clear draft"}
            </button>
          </div>
        )}
        {problem && (
          <div className="mt-4 border-l-4 border-[var(--medium)] px-4 py-1">
            <p>The AI could not write a draft. You can write it yourself.</p>
            <p className="mt-1 text-sm text-[var(--text-muted)]">{problem}</p>
          </div>
        )}
      </div>
    </div>
  );
}
