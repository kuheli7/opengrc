"use client";

import { useState } from "react";

import DashboardLayout from "../../components/DashboardLayout";
import Loaded from "../../components/Loaded";
import { useProject, useUser } from "../../components/Session";
import { useApi } from "../../lib/useApi";

import RiskForm from "./RiskForm";
import ControlForm from "./ControlForm";
import AiRiskControlDraft from "./AiRiskControlDraft";

export default function RisksControlsPage() {
  const { project, label, inProject } = useProject();
  const { can } = useUser();

  const objectives = useApi(
    can("view", "objective") ? inProject("/objectives") : null,
  );

  const risks = useApi(
    can("view", "risk") ? inProject("/risks") : null,
  );

  const controls = useApi(
    can("view", "control") ? inProject("/controls") : null,
  );

  const [addingRisk, setAddingRisk] = useState(false);
  const [editingRisk, setEditingRisk] = useState(null);

  const [addingControl, setAddingControl] = useState(false);
  const [editingControl, setEditingControl] = useState(null);

  const [addingAiDraft, setAddingAiDraft] = useState(false);

  const riskOne = label("risk").toLowerCase();
  const riskMany = label("risk", "many");

  const controlOne = label("control").toLowerCase();
  const controlMany = label("control", "many");

  function objectiveName(id) {
    return (
      objectives.data?.find((objective) => objective.id === id)?.title ??
      "Unknown objective"
    );
  }

  function riskNames(ids) {
    return (ids ?? [])
      .map((id) => risks.data?.find((risk) => risk.id === id)?.title)
      .filter(Boolean);
  }

  function handleRiskSaved() {
    setAddingRisk(false);
    setEditingRisk(null);
    risks.reload();
  }

  function handleControlSaved() {
    setAddingControl(false);
    setEditingControl(null);
    controls.reload();
  }

  function handleAiSaved() {
    setAddingAiDraft(false);
    risks.reload();
    controls.reload();
  }

  return (
    <DashboardLayout>
      <div className="dashboard-header">
        <div>
          <p className="eyebrow">AUDIT PLANNING</p>
          <h1 className="page-heading">
            {riskMany} & {controlMany}
          </h1>
          <p className="page-subtitle">
            Identify audit risks and define the controls that address them.
          </p>
        </div>
      </div>

      {!project ? (
        <section className="dashboard-card">
          <p>Please select a project to view its risks and controls.</p>
        </section>
      ) : (
        <>
          {/* RISKS SECTION */}
          <section className="dashboard-card mb-6">
            <div className="section-heading">
              <div>
                <h2>{riskMany}</h2>
                <p className="text-sm text-[var(--text-muted)]">
                  Risks associated with the objectives of {project.name}.
                </p>
              </div>

              <div className="flex flex-wrap gap-2">
                {can("create", "risk") &&
                  !addingRisk &&
                  !editingRisk &&
                  !addingAiDraft && (
                    <button
                      type="button"
                      className="primary-button"
                      onClick={() => {
                        setAddingRisk(true);
                        setAddingControl(false);
                        setEditingControl(null);
                      }}
                    >
                      + New {riskOne}
                    </button>
                  )}
              </div>
            </div>

            {/* AI GENERATOR CLICKABLE CARD */}
            {can("create", "risk") &&
              can("create", "control") &&
              !addingAiDraft &&
              !addingRisk &&
              !editingRisk &&
              !addingControl &&
              !editingControl && (
                <button
                  type="button"
                  onClick={() => setAddingAiDraft(true)}
                  className="group mb-6 flex w-full items-center justify-between gap-4 rounded-xl border-2 border-[var(--border)] bg-[var(--surface)] p-5 text-left transition-all duration-200 hover:border-[var(--accent)] hover:shadow-md"
                >
                  <div className="flex items-center gap-4">
                    <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-[var(--background)] text-2xl">
                      ✨
                    </div>

                    <div>
                      <h3 className="text-base font-bold">
                        AI Risk & Control Generator
                      </h3>

                      <p className="mt-1 text-sm text-[var(--text-muted)]">
                        Generate audit risks and related controls
                        automatically using AI.
                      </p>

                      <span className="mt-3 inline-flex items-center rounded-md bg-[var(--background)] px-3 py-1.5 text-sm font-semibold text-[var(--accent)]">
                        Open AI Generator →
                      </span>
                    </div>
                  </div>

                  <span className="hidden text-2xl text-[var(--accent)] transition-transform group-hover:translate-x-1 sm:block">
                    →
                  </span>
                </button>
              )}

            {/* AI GENERATOR COMPONENT */}
            {addingAiDraft && (
              <div className="mb-6">
                <Loaded
                  result={objectives}
                  empty="Create an objective before generating AI risks."
                >
                  {(rows) => (
                    <AiRiskControlDraft
                      project={project}
                      objectives={rows}
                      existingRisks={risks.data ?? []}
                      onSaved={handleAiSaved}
                      onCancel={() => setAddingAiDraft(false)}
                    />
                  )}
                </Loaded>
              </div>
            )}

            {/* MANUAL RISK FORM */}
            {(addingRisk || editingRisk) && (
              <div className="mb-6 rounded-lg border border-[var(--border)] p-4">
                <h3 className="mb-4 font-semibold">
                  {editingRisk ? `Edit ${riskOne}` : `New ${riskOne}`}
                </h3>

                <Loaded
                  result={objectives}
                  empty="Create an objective before adding a risk."
                >
                  {(rows) => (
                    <RiskForm
                      key={editingRisk?.id ?? "new"}
                      project={project}
                      objectives={rows}
                      initial={editingRisk}
                      onSaved={handleRiskSaved}
                      onCancel={() => {
                        setAddingRisk(false);
                        setEditingRisk(null);
                      }}
                    />
                  )}
                </Loaded>
              </div>
            )}

            {/* EXISTING RISKS */}
            <Loaded result={risks} empty={`No ${riskMany.toLowerCase()} yet.`}>
              {(rows) => (
                <div className="flex flex-col gap-4">
                  {rows.map((risk) => (
                    <article
                      key={risk.id}
                      className="rounded-lg border border-[var(--border)] p-4"
                    >
                      <div className="flex items-start justify-between gap-4">
                        <div>
                          <p className="text-sm text-[var(--text-muted)]">
                            Risk R{risk.id}
                          </p>

                          <h3 className="mt-1 font-semibold">
                            {risk.title}
                          </h3>

                          {risk.description && (
                            <p className="mt-2 text-sm text-[var(--text-muted)]">
                              {risk.description}
                            </p>
                          )}

                          <div className="mt-3 flex flex-wrap gap-4 text-sm">
                            <span>
                              <strong>Objective:</strong>{" "}
                              {objectiveName(risk.objective_id)}
                            </span>

                            <span>
                              <strong>Rating:</strong> {risk.rating}
                            </span>
                          </div>
                        </div>

                        {can("edit", "risk") && (
                          <button
                            className="text-link shrink-0"
                            onClick={() => {
                              setAddingRisk(false);
                              setAddingControl(false);
                              setAddingAiDraft(false);
                              setEditingControl(null);
                              setEditingRisk(risk);
                            }}
                          >
                            Edit
                          </button>
                        )}
                      </div>
                    </article>
                  ))}
                </div>
              )}
            </Loaded>
          </section>

          {/* CONTROLS SECTION */}
          <section className="dashboard-card">
            <div className="section-heading">
              <div>
                <h2>{controlMany}</h2>
                <p className="text-sm text-[var(--text-muted)]">
                  Controls linked to the project&apos;s risks.
                </p>
              </div>

              {can("create", "control") &&
                !addingControl &&
                !editingControl &&
                !addingAiDraft && (
                  <button
                    className="primary-button"
                    onClick={() => {
                      setAddingControl(true);
                      setEditingControl(null);
                      setAddingRisk(false);
                      setEditingRisk(null);
                    }}
                  >
                    + New {controlOne}
                  </button>
                )}
            </div>

            {/* MANUAL CONTROL FORM */}
            {(addingControl || editingControl) && (
              <div className="mb-6 rounded-lg border border-[var(--border)] p-4">
                <h3 className="mb-4 font-semibold">
                  {editingControl
                    ? `Edit ${controlOne}`
                    : `New ${controlOne}`}
                </h3>

                <Loaded
                  result={risks}
                  empty="Create a risk before adding a control."
                >
                  {(rows) => (
                    <ControlForm
                      key={editingControl?.id ?? "new"}
                      project={project}
                      risks={rows}
                      initial={editingControl}
                      onSaved={handleControlSaved}
                      onCancel={() => {
                        setAddingControl(false);
                        setEditingControl(null);
                      }}
                    />
                  )}
                </Loaded>
              </div>
            )}

            {/* EXISTING CONTROLS */}
            <Loaded
              result={controls}
              empty={`No ${controlMany.toLowerCase()} yet.`}
            >
              {(rows) => (
                <div className="flex flex-col gap-4">
                  {rows.map((control) => {
                    const linkedRisks = riskNames(control.risks);

                    return (
                      <article
                        key={control.id}
                        className="rounded-lg border border-[var(--border)] p-4"
                      >
                        <div className="flex items-start justify-between gap-4">
                          <div>
                            <p className="text-sm text-[var(--text-muted)]">
                              Control C{control.id}
                            </p>

                            <h3 className="mt-1 font-semibold">
                              {control.title}
                            </h3>

                            {control.description && (
                              <p className="mt-2 text-sm text-[var(--text-muted)]">
                                {control.description}
                              </p>
                            )}

                            <div className="mt-3 text-sm">
                              <strong>Linked risks:</strong>{" "}
                              {linkedRisks.length
                                ? linkedRisks.join(", ")
                                : "No risks linked"}
                            </div>
                          </div>

                          {can("edit", "control") && (
                            <button
                              className="text-link shrink-0"
                              onClick={() => {
                                setAddingControl(false);
                                setEditingControl(control);
                                setAddingRisk(false);
                                setAddingAiDraft(false);
                                setEditingRisk(null);
                              }}
                            >
                              Edit
                            </button>
                          )}
                        </div>
                      </article>
                    );
                  })}
                </div>
              )}
            </Loaded>
          </section>
        </>
      )}
    </DashboardLayout>
  );
}