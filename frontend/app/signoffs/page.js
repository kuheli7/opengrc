"use client";

import { useState } from "react";

import DashboardLayout from "../../components/DashboardLayout";
import { useProject, useUser } from "../../components/Session";
import { api } from "../../lib/api";
import { useApi } from "../../lib/useApi";

export default function SignoffsPage() {
  const { project, inProject } = useProject();
  const { user, can } = useUser();

  const tests = useApi(
    can("view", "controltest") ? inProject("/tests") : null,
  );

  const controls = useApi(
    can("view", "control") ? inProject("/controls") : null,
  );

  const signoffs = useApi(
    can("view", "signoff") ? inProject("/sign-offs") : null,
  );

  const people = useApi(
    can("view", "user") ? "/users" : null,
  );

  const [signingId, setSigningId] = useState(null);
  const [actionError, setActionError] = useState("");
  const [actionMessage, setActionMessage] = useState("");

  const testRows = tests.data ?? [];
  const controlRows = controls.data ?? [];
  const signoffRows = signoffs.data ?? [];
  const userRows = people.data ?? [];

  function controlName(controlId) {
    return (
      controlRows.find((control) => control.id === controlId)?.title ??
      "Unknown control"
    );
  }

  function personName(personId) {
    const person = userRows.find((item) => item.id === personId);

    if (!person) return "Unknown user";

    const name = [person.first_name, person.last_name]
      .filter(Boolean)
      .join(" ");

    return name || person.username;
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

  function dateLabel(value) {
    if (!value) return "—";

    return new Date(value).toLocaleString();
  }

  const validSignoffs = signoffRows.filter(
    (item) => !item.invalidated_at,
  );

  const pendingTests = testRows
    .filter(
      (test) =>
        test.result !== "not_concluded" &&
        !validSignoffs.some(
          (signoff) => signoff.test_id === test.id,
        ),
    )
    .sort((a, b) => b.id - a.id);

  async function handleSignOff(test) {
    setSigningId(test.id);
    setActionError("");
    setActionMessage("");

    try {
      await api(`/tests/${test.id}/sign-off`, {
        method: "POST",
      });

      setActionMessage(`Test T${test.id} was signed off successfully.`);

      signoffs.reload();
    } catch (error) {
      setActionError(`T${test.id}: ${error.message}`);
    } finally {
      setSigningId(null);
    }
  }

  const loading =
    tests.loading ||
    controls.loading ||
    signoffs.loading ||
    people.loading;

  const error =
    tests.error ||
    controls.error ||
    signoffs.error ||
    people.error;

  return (
    <DashboardLayout>
      <div className="dashboard-header">
        <div>
          <p className="eyebrow">AUDIT REVIEW</p>
          <h1 className="page-heading">Sign-offs</h1>
          <p className="page-subtitle">
            Review completed control tests and track their approval history.
          </p>
        </div>
      </div>

      {!project ? (
        <section className="dashboard-card">
          <p className="text-sm text-[var(--text-muted)]">
            Select a project to view its sign-offs.
          </p>
        </section>
      ) : loading ? (
        <section className="dashboard-card">
          <p>Loading sign-off information...</p>
        </section>
      ) : error ? (
        <section className="dashboard-card">
          <p className="text-sm text-[var(--high)]">
            {error.message}
          </p>
        </section>
      ) : (
        <>
          {actionError && (
            <div
              className="mb-4 rounded-lg border border-[var(--high)] p-3 text-sm"
              role="alert"
            >
              {actionError}
            </div>
          )}

          {actionMessage && (
            <div
              className="mb-4 rounded-lg border border-[var(--border)] p-3 text-sm"
              role="status"
            >
              {actionMessage}
            </div>
          )}

          {/* Pending sign-offs */}

          <section className="dashboard-card mb-6">
            <div className="section-heading">
              <div>
                <h2>Pending Sign-offs</h2>
                <p className="text-sm text-[var(--text-muted)]">
                  Completed tests waiting for an approval decision.
                </p>
              </div>

              <span className="rounded-full border border-[var(--border)] px-3 py-1 text-sm">
                {pendingTests.length} pending
              </span>
            </div>

            {pendingTests.length === 0 ? (
              <p className="py-4 text-sm text-[var(--text-muted)]">
                No completed tests are waiting for sign-off.
              </p>
            ) : (
              <div className="table-wrapper">
                <table className="projects-table">
                  <thead>
                    <tr>
                      <th>REF</th>
                      <th>CONTROL</th>
                      <th>ROUND</th>
                      <th>RESULT</th>
                      <th>TESTER</th>
                      <th>ACTION</th>
                    </tr>
                  </thead>

                  <tbody>
                    {pendingTests.map((test) => (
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

                        <td>
                          {test.tester_id
                            ? personName(test.tester_id)
                            : "Unassigned"}
                        </td>

                        <td>
                          {can("sign_off", "controltest") ? (
                            <button
                              className="primary-button"
                              disabled={signingId === test.id}
                              onClick={() => handleSignOff(test)}
                            >
                              {signingId === test.id
                                ? "Signing..."
                                : "Sign Off"}
                            </button>
                          ) : (
                            <span className="text-sm text-[var(--text-muted)]">
                              Approval required
                            </span>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            <p className="mt-4 text-xs text-[var(--text-muted)]">
              Only Admins and Project Managers can sign off tests.
              The backend checks whether the selected user is eligible
              to approve each test.
            </p>
          </section>

          {/* Sign-off history */}

          <section className="dashboard-card">
            <div className="section-heading">
              <div>
                <h2>Sign-off History</h2>
                <p className="text-sm text-[var(--text-muted)]">
                  All sign-off records, including invalidated approvals.
                </p>
              </div>

              <span className="rounded-full border border-[var(--border)] px-3 py-1 text-sm">
                {signoffRows.length} records
              </span>
            </div>

            {signoffRows.length === 0 ? (
              <p className="py-4 text-sm text-[var(--text-muted)]">
                No sign-off history is available for this project.
              </p>
            ) : (
              <div className="table-wrapper">
                <table className="projects-table">
                  <thead>
                    <tr>
                      <th>REF</th>
                      <th>CONTROL</th>
                      <th>SIGNED BY</th>
                      <th>SIGNED AT</th>
                      <th>TYPE</th>
                      <th>STATUS</th>
                      <th>INVALIDATED BY</th>
                    </tr>
                  </thead>

                  <tbody>
                    {signoffRows.map((item) => {
                      const test = testRows.find(
                        (row) => row.id === item.test_id,
                      );

                      return (
                        <tr key={item.id}>
                          <td>T{item.test_id}</td>

                          <td className="project-name">
                            {test
                              ? controlName(test.control_id)
                              : "Unknown control"}
                          </td>

                          <td>{personName(item.signed_by_id)}</td>

                          <td>{dateLabel(item.signed_at)}</td>

                          <td>
                            {item.admin_override ? (
                              <span className="rounded-full border border-[var(--border)] px-2 py-1 text-sm">
                                Admin override
                              </span>
                            ) : (
                              "Standard"
                            )}
                          </td>

                          <td>
                            {item.invalidated_at ? (
                              <span className="rounded-full border border-[var(--high)] px-2 py-1 text-sm">
                                Invalidated
                              </span>
                            ) : (
                              <span className="rounded-full border border-[var(--border)] px-2 py-1 text-sm">
                                Valid
                              </span>
                            )}
                          </td>

                          <td>
                            {item.invalidated_by_id
                              ? personName(item.invalidated_by_id)
                              : "—"}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}

            {signoffRows.some((item) => item.invalidated_at) && (
              <div className="mt-5 rounded-lg border border-[var(--border)] p-4">
                <h3 className="mb-2 font-semibold">
                  Invalidation Details
                </h3>

                {signoffRows
                  .filter((item) => item.invalidated_at)
                  .map((item) => (
                    <div
                      key={item.id}
                      className="mb-3 text-sm last:mb-0"
                    >
                      <p className="font-medium">
                        Test T{item.test_id}
                      </p>

                      <p className="text-[var(--text-muted)]">
                        {item.invalidated_reason ||
                          "No reason recorded."}
                      </p>

                      <p className="text-xs text-[var(--text-muted)]">
                        {dateLabel(item.invalidated_at)}
                      </p>
                    </div>
                  ))}
              </div>
            )}
          </section>
        </>
      )}
    </DashboardLayout>
  );
}