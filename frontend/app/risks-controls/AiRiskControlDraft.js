"use client";

import { useState } from "react";
import { api } from "../../lib/api";

export default function AiRiskControlDraft({
  project,
  objectives,
  existingRisks,
  onSaved,
  onCancel,
}) {
  const [objectiveId, setObjectiveId] = useState("");
  const [draft, setDraft] = useState(null);
  const [draftId, setDraftId] = useState(null);
  const [reviewed, setReviewed] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const ratings = project?.settings?.risk_ratings ?? [];

  const selectedObjective = objectives.find(
    (objective) => String(objective.id) === objectiveId,
  );

  async function generateDraft() {
    if (!selectedObjective) {
      setError("Please select an objective first.");
      return;
    }

    if (!ratings.length) {
      setError("Configure risk ratings in project settings first.");
      return;
    }

    setBusy(true);
    setError("");
    setDraft(null);
    setDraftId(null);
    setReviewed(false);

    try {
      const relatedRisks = existingRisks
        .filter((risk) => risk.objective_id === selectedObjective.id)
        .map((risk) => ({
          title: risk.title,
          description: risk.description,
          rating: risk.rating,
        }));

      const context = [
        `Project: ${project.name}`,
        `Project description: ${project.description || "Not provided"}`,
        `Objective: ${selectedObjective.title}`,
        `Objective description: ${selectedObjective.description || "Not provided"}`,
        `Existing risks for this objective: ${JSON.stringify(relatedRisks)}`,
      ].join("\n\n");

      const reply = await api("/ai/drafts", {
        method: "POST",
        body: {
          feature: "risk_control_drafter",
          inputs: {
            type: "risk",
            context,
            risk_ratings: ratings,
          },
        },
      });

      if (!reply.output) {
        throw new Error(reply.error || "The AI could not generate a draft.");
      }

      setDraft(reply.output);
      setDraftId(reply.id);
    } catch (err) {
      setError(err.message || "Failed to generate the AI draft.");
    } finally {
      setBusy(false);
    }
  }

  function updateRisk(index, field, value) {
    setDraft((current) => ({
      ...current,
      risks: current.risks.map((risk, i) =>
        i === index ? { ...risk, [field]: value } : risk,
      ),
    }));
  }

  function updateControl(riskIndex, controlIndex, field, value) {
    setDraft((current) => ({
      ...current,
      risks: current.risks.map((risk, i) =>
        i === riskIndex
          ? {
              ...risk,
              controls: risk.controls.map((control, j) =>
                j === controlIndex
                  ? { ...control, [field]: value }
                  : control,
              ),
            }
          : risk,
      ),
    }));
  }

  async function reviewDraft(accept) {
    setBusy(true);
    setError("");

    try {
      await api(`/ai/drafts/${draftId}/review`, {
        method: "POST",
        body: {
          accept,
          edited: accept ? draft : undefined,
        },
      });

      if (!accept) {
        setDraft(null);
        setDraftId(null);
        setReviewed(false);
        return;
      }

      setReviewed(true);
    } catch (err) {
      setError(err.message || "Unable to review the draft.");
    } finally {
      setBusy(false);
    }
  }

  async function createRecords() {
    setBusy(true);
    setError("");

    try {
      for (const riskDraft of draft.risks) {
        const risk = await api("/risks", {
          method: "POST",
          body: {
            objective_id: selectedObjective.id,
            title: riskDraft.title.trim(),
            description: riskDraft.description.trim(),
            rating: riskDraft.rating,
          },
        });

        for (const controlDraft of riskDraft.controls) {
          await api("/controls", {
            method: "POST",
            body: {
              project_id: project.id,
              risks: [risk.id],
              title: controlDraft.title.trim(),
              description: controlDraft.description.trim(),
            },
          });
        }
      }

      onSaved();
    } catch (err) {
      setError(
        `Some records may already have been created. ${err.message || "Please check the risks and controls before retrying."}`,
      );
    } finally {
      setBusy(false);
    }
  }

    return (
    <section className="overflow-hidden rounded-xl border-2 border-[var(--border)] bg-[var(--surface)] shadow-sm">
      {/* AI Header */}
      <div className="border-b border-[var(--border)] bg-[var(--surface)] p-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-lg bg-[var(--background)] text-xl">
              ✨
            </div>

            <div>
              <h3 className="text-lg font-bold">
                AI Risk & Control Generator
              </h3>
              <p className="text-xs text-[var(--text-muted)]">
                AI-powered audit planning assistance
              </p>
            </div>
          </div>

          <span className="rounded-full border border-[var(--border)] px-3 py-1 text-xs font-semibold">
            AI DRAFT
          </span>
        </div>

        <p className="mt-4 text-sm text-[var(--text-muted)]">
          Generate suggested audit risks and related controls based on your
          project objectives. Review and edit the suggestions before creating
          actual records.
        </p>
      </div>

      {/* Objective Selection */}
      <div className="space-y-4 p-5">
        <div>
          <label className="mb-2 block text-sm font-semibold">
            Select Audit Objective
          </label>

          <select
            className="form-input w-full"
            value={objectiveId}
            onChange={(event) => setObjectiveId(event.target.value)}
            disabled={busy || reviewed}
          >
            <option value="">Choose an objective</option>
            {objectives.map((objective) => (
              <option key={objective.id} value={objective.id}>
                {objective.title}
              </option>
            ))}
          </select>
        </div>

        {!reviewed && (
          <button
            type="button"
            className="primary-button w-full sm:w-auto"
            onClick={generateDraft}
            disabled={busy || !objectiveId}
          >
            {busy ? "Generating..." : "✨ Generate AI Draft"}
          </button>
        )}

        {/* Generated Draft */}
        {draft && (
          <div className="mt-5 space-y-5 border-t border-[var(--border)] pt-5">
            <div>
              <h4 className="text-base font-bold">
                {reviewed ? "Approved AI Draft" : "Review AI Suggestions"}
              </h4>
              <p className="mt-1 text-sm text-[var(--text-muted)]">
                {reviewed
                  ? "Your suggestions have been approved. You can now create the records."
                  : "Review the generated risks and controls. You can edit the suggestions before approval."}
              </p>
            </div>

            {draft.risks.map((risk, riskIndex) => (
              <article
                key={riskIndex}
                className="rounded-lg border border-[var(--border)] p-4"
              >
                <h5 className="mb-4 font-bold">
                  Risk {riskIndex + 1}
                </h5>

                <label className="mb-1 block text-sm font-medium">
                  Risk title
                </label>
                <input
                  className="form-input mb-3 w-full"
                  value={risk.title}
                  disabled={reviewed || busy}
                  onChange={(event) =>
                    updateRisk(riskIndex, "title", event.target.value)
                  }
                />

                <label className="mb-1 block text-sm font-medium">
                  Description
                </label>
                <textarea
                  className="form-input mb-3 w-full"
                  rows={3}
                  value={risk.description}
                  disabled={reviewed || busy}
                  onChange={(event) =>
                    updateRisk(riskIndex, "description", event.target.value)
                  }
                />

                <label className="mb-1 block text-sm font-medium">
                  Risk rating
                </label>
                <select
                  className="form-input mb-4 w-full"
                  value={risk.rating}
                  disabled={reviewed || busy}
                  onChange={(event) =>
                    updateRisk(riskIndex, "rating", event.target.value)
                  }
                >
                  {ratings.map((rating) => (
                    <option key={rating} value={rating}>
                      {rating}
                    </option>
                  ))}
                </select>

                <div className="border-t border-[var(--border)] pt-4">
                  <h6 className="mb-3 font-semibold">
                    Suggested Controls
                  </h6>

                  {risk.controls.map((control, controlIndex) => (
                    <div
                      key={controlIndex}
                      className="mb-3 rounded-lg border border-[var(--border)] bg-[var(--surface)] p-3"
                    >
                      <label className="mb-1 block text-sm font-medium">
                        Control title
                      </label>
                      <input
                        className="form-input mb-2 w-full"
                        value={control.title}
                        disabled={reviewed || busy}
                        onChange={(event) =>
                          updateControl(
                            riskIndex,
                            controlIndex,
                            "title",
                            event.target.value,
                          )
                        }
                      />

                      <label className="mb-1 block text-sm font-medium">
                        Control description
                      </label>
                      <textarea
                        className="form-input w-full"
                        rows={2}
                        value={control.description}
                        disabled={reviewed || busy}
                        onChange={(event) =>
                          updateControl(
                            riskIndex,
                            controlIndex,
                            "description",
                            event.target.value,
                          )
                        }
                      />
                    </div>
                  ))}
                </div>
              </article>
            ))}

            {!reviewed ? (
              <div className="flex flex-wrap gap-3">
                <button
                  type="button"
                  className="primary-button"
                  disabled={busy}
                  onClick={() => reviewDraft(true)}
                >
                  {busy ? "Processing..." : "Approve Draft"}
                </button>

                <button
                  type="button"
                  className="secondary-button"
                  disabled={busy}
                  onClick={() => reviewDraft(false)}
                >
                  Reject Draft
                </button>
              </div>
            ) : (
              <button
                type="button"
                className="primary-button"
                disabled={busy}
                onClick={createRecords}
              >
                {busy ? "Creating Records..." : "Create Risks & Controls"}
              </button>
            )}
          </div>
        )}

        {error && (
          <p className="text-sm text-red-500" role="alert">
            {error}
          </p>
        )}

        <div className="border-t border-[var(--border)] pt-4">
          <button
            type="button"
            className="text-link"
            disabled={busy}
            onClick={onCancel}
          >
            Cancel AI Draft
          </button>
        </div>
      </div>
    </section>
  );
}