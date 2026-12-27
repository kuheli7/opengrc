"use client";

import { useState } from "react";

import DashboardLayout from "../../components/DashboardLayout";

const NAMES = {
  duplicate_payment: "Duplicate payment",
  same_person: "Same-person entry and approval",
  split_purchase: "Split purchase",
};

const sampleFlags = [
  {
    id: 1,
    check_name: "duplicate_payment",
    records: ["P1", "P2"],
    reason: "INV-10 of 500 paid 2 times to V01",
    status: "open",
    rejection_reason: "",
  },
  {
    id: 2,
    check_name: "same_person",
    records: ["P7"],
    reason: "E05 both entered and approved this",
    status: "open",
    rejection_reason: "",
  },
  {
    id: 3,
    check_name: "split_purchase",
    records: ["P8", "P9"],
    reason: "V03: 2 bills total 60000",
    status: "open",
    rejection_reason: "",
  },
];

export default function FlagsPage() {
  const [flags, setFlags] = useState(sampleFlags);
  const [filter, setFilter] = useState("all");
  const [rejecting, setRejecting] = useState(null);
  const [error, setError] = useState("");

  const shown = flags.filter((f) => filter === "all" || f.status === filter);

  function setStatus(id, status, reason = "") {
    setFlags(flags.map((f) => (f.id === id ? { ...f, status, rejection_reason: reason } : f)));
    setRejecting(null);
    setError("");
  }

  function reject(event, id) {
    event.preventDefault();
    const reason = new FormData(event.currentTarget).get("reason").trim();

    if (!reason) {
      setError("Say why you reject this flag.");
      return;
    }

    setStatus(id, "rejected", reason);
  }

  return (
    <DashboardLayout>
      <div className="dashboard-header">
        <div>
          <p className="eyebrow">REVIEW &amp; ACTIONS</p>
          <h1 className="page-heading">Flags</h1>
          <p className="page-subtitle">Confirm or reject what the CSV checks found.</p>
        </div>

        <label className="flex flex-col gap-1">
          Show
          <select
            value={filter}
            onChange={(event) => setFilter(event.target.value)}
            className="rounded border p-2 bg-[var(--bg-card)]"
          >
            <option value="all">All</option>
            <option value="open">Open</option>
            <option value="confirmed">Confirmed</option>
            <option value="rejected">Rejected</option>
          </select>
        </label>
      </div>

      <section className="dashboard-card">
        {shown.length === 0 ? (
          <p>No flags to show. Change the filter to see others.</p>
        ) : (
          <div className="table-wrapper">
            <table className="projects-table">
              <thead>
                <tr>
                  <th>CHECK</th>
                  <th>RECORDS</th>
                  <th>REASON</th>
                  <th>STATUS</th>
                  <th>ACTION</th>
                </tr>
              </thead>
              <tbody>
                {shown.map((flag) => (
                  <tr key={flag.id}>
                    <td className="project-name">{NAMES[flag.check_name]}</td>
                    <td>{flag.records.join(", ")}</td>
                    <td>{flag.reason}</td>
                    <td>
                      {flag.status}
                      {flag.rejection_reason && <p>Why: {flag.rejection_reason}</p>}
                    </td>
                    <td>
                      {rejecting === flag.id ? (
                        <form onSubmit={(event) => reject(event, flag.id)} className="flex gap-2">
                          <input
                            name="reason"
                            aria-label="Reason for rejecting"
                            placeholder="Reason"
                            className="rounded border p-1"
                          />
                          <button type="submit" className="text-link">
                            Save
                          </button>
                          <button
                            type="button"
                            className="text-link"
                            onClick={() => {
                              setRejecting(null);
                              setError("");
                            }}
                          >
                            Cancel
                          </button>
                        </form>
                      ) : (
                        <div className="flex gap-3">
                          <button
                            type="button"
                            className="text-link"
                            onClick={() => setStatus(flag.id, "confirmed")}
                          >
                            Confirm
                          </button>
                          <button
                            type="button"
                            className="text-link"
                            onClick={() => {
                              setRejecting(flag.id);
                              setError("");
                            }}
                          >
                            Reject
                          </button>
                        </div>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {error && (
          <p role="alert" className="mt-3 text-[var(--high)]">
            {error}
          </p>
        )}
      </section>
    </DashboardLayout>
  );
}