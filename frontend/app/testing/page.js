"use client";

import { useState } from "react";

import DashboardLayout from "../../components/DashboardLayout";
import Loaded from "../../components/Loaded";
import { useProject, useUser } from "../../components/Session";
import { useApi } from "../../lib/useApi";
import TestForm from "./TestForm";
import SampleForm from "./SampleForm";

export default function TestingPage() {
  const { project, label, inProject } = useProject();
  const { can } = useUser();

  const tests = useApi(
    can("view", "controltest") ? inProject("/tests") : null,
  );

  const { data: controls = [] } = useApi(
    can("view", "control") ? inProject("/controls") : null,
  );

  const samples = useApi(
    can("view", "sample") ? inProject("/samples") : null,
  );

  const [addingTest, setAddingTest] = useState(false);
  const [editingTest, setEditingTest] = useState(null);
  const [expandedTest, setExpandedTest] = useState(null);
  const [sampleTestId, setSampleTestId] = useState(null);
  const [editingSample, setEditingSample] = useState(null);

  function controlName(controlId) {
    return (
      controls.find((control) => control.id === controlId)?.title ??
      "Unknown control"
    );
  }

  function resultLabel(result) {
    return (
      {
        not_concluded: "Not concluded",
        passed: "Passed",
        failed: "Failed",
      }[result] ?? result
    );
  }

  function sampleResultLabel(result) {
    return (
      {
        not_tested: "Not tested",
        passed: "Passed",
        exception: "Exception",
      }[result] ?? result
    );
  }

  function samplesFor(testId) {
    return (samples.data ?? []).filter(
      (sample) => sample.test_id === testId,
    );
  }

  const one = label("test").toLowerCase();
  const many = label("test", "many");

  return (
    <DashboardLayout>
      <div className="dashboard-header">
        <div>
          <p className="eyebrow">AUDIT EXECUTION</p>
          <h1 className="page-heading">{many}</h1>
          <p className="page-subtitle">
            Plan testing procedures, record results, and review samples.
          </p>
        </div>

        {project &&
          can("create", "controltest") &&
          !addingTest &&
          !editingTest && (
            <button
              className="primary-button"
              onClick={() => setAddingTest(true)}
            >
              + New {one}
            </button>
          )}
      </div>

      {(addingTest || editingTest) && (
        <section className="dashboard-card mb-6">
          <div className="section-heading">
            <h2>{editingTest ? `Edit ${one}` : `New ${one}`}</h2>
          </div>

          <TestForm
            key={editingTest?.id ?? "new"}
            test={editingTest}
            onSaved={() => {
              setAddingTest(false);
              setEditingTest(null);
              tests.reload();
            }}
            onCancel={() => {
              setAddingTest(false);
              setEditingTest(null);
            }}
          />
        </section>
      )}

      <section className="dashboard-card">
        <Loaded result={tests} empty={`No ${many.toLowerCase()} yet.`}>
          {(rows) => {
            const ordered = [...rows].sort((a, b) => b.id - a.id);

            return (
              <div className="table-wrapper">
                <table className="projects-table">
                  <thead>
                    <tr>
                      <th>REF</th>
                      <th>CONTROL</th>
                      <th>ROUND</th>
                      <th>RESULT</th>
                      <th>SAMPLES</th>
                      <th>ACTIONS</th>
                    </tr>
                  </thead>

                  <tbody>
                    {ordered.map((test) => {
                      const ownSamples = samplesFor(test.id);
                      const expanded = expandedTest === test.id;

                      return (
                        <tr key={test.id}>
                          <td>T{test.id}</td>
                          <td className="project-name">
                            {controlName(test.control_id)}
                          </td>
                          <td>{test.round}</td>
                          <td>
                            <span className="rounded-full border border-[var(--border)] px-2 py-1 text-sm">
                              {resultLabel(test.result)}
                            </span>
                          </td>
                          <td>{ownSamples.length}</td>
                          <td>
                            <div className="flex flex-wrap gap-3">
                              <button
                                className="text-link"
                                onClick={() =>
                                  setExpandedTest(
                                    expanded ? null : test.id,
                                  )
                                }
                              >
                                {expanded ? "Hide samples" : "View samples"}
                              </button>

                              {can("edit", "controltest") && (
                                <button
                                  className="text-link"
                                  onClick={() => setEditingTest(test)}
                                >
                                  Edit
                                </button>
                              )}
                            </div>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>

                {expandedTest !== null &&
                  (() => {
                    const selected = rows.find(
                      (test) => test.id === expandedTest,
                    );

                    if (!selected) return null;

                    const ownSamples = samplesFor(selected.id);

                    return (
                      <div className="mt-6 rounded-lg border border-[var(--border)] p-4">
                        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
                          <div>
                            <h2 className="text-lg font-semibold">
                              Samples for T{selected.id}
                            </h2>
                            <p className="text-sm text-[var(--text-muted)]">
                              {controlName(selected.control_id)} — {selected.round}
                            </p>
                          </div>

                          {can("create", "sample") && (
                            <button
                              className="primary-button"
                              onClick={() => {
                                setSampleTestId(selected.id);
                                setEditingSample(null);
                              }}
                            >
                              + Add sample
                            </button>
                          )}
                        </div>

                        {sampleTestId === selected.id && (
                          <div className="mb-5 rounded-lg border border-[var(--border)] p-4">
                            <h3 className="mb-4 font-semibold">
                              {editingSample ? "Edit sample" : "New sample"}
                            </h3>

                            <SampleForm
                              key={editingSample?.id ?? "new"}
                              sample={editingSample}
                              testId={selected.id}
                              onSaved={() => {
                                setSampleTestId(null);
                                setEditingSample(null);
                                samples.reload();
                              }}
                              onCancel={() => {
                                setSampleTestId(null);
                                setEditingSample(null);
                              }}
                            />
                          </div>
                        )}

                        {ownSamples.length === 0 ? (
                          <p className="text-sm text-[var(--text-muted)]">
                            No samples recorded yet.
                          </p>
                        ) : (
                          <div className="table-wrapper">
                            <table className="projects-table">
                              <thead>
                                <tr>
                                  <th>REFERENCE</th>
                                  <th>DESCRIPTION</th>
                                  <th>RESULT</th>
                                  <th>NOTES</th>
                                  <th>ACTIONS</th>
                                </tr>
                              </thead>

                              <tbody>
                                {ownSamples.map((sample) => (
                                  <tr key={sample.id}>
                                    <td>{sample.reference}</td>
                                    <td>{sample.description || "—"}</td>
                                    <td>
                                      {sampleResultLabel(sample.result)}
                                    </td>
                                    <td>{sample.notes || "—"}</td>
                                    <td>
                                      {can("edit", "sample") && (
                                        <button
                                          className="text-link"
                                          onClick={() => {
                                            setSampleTestId(selected.id);
                                            setEditingSample(sample);
                                          }}
                                        >
                                          Edit
                                        </button>
                                      )}
                                    </td>
                                  </tr>
                                ))}
                              </tbody>
                            </table>
                          </div>
                        )}
                      </div>
                    );
                  })()}
              </div>
            );
          }}
        </Loaded>
      </section>
    </DashboardLayout>
  );
}