"use client";

import { useState } from "react";

import { api } from "../../lib/api";

export default function LoginPage() {
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function logIn(event) {
    event.preventDefault();
    const body = Object.fromEntries(new FormData(event.currentTarget));
    setBusy(true);
    setError("");

    try {
      await api("/auth/login", { method: "POST", body });
      window.location.replace("/");
    } catch (problem) {
      setError(problem.message);
      setBusy(false);
    }
  }

  return (
    <main className="message-page">
      <div className="brand">
        open<span>GRC</span>
      </div>

      {/* method="post" keeps the password out of the address bar if the page is still loading. */}
      <form method="post" onSubmit={logIn} className="dashboard-card login-card">
        <h1 className="page-heading">Log in</h1>

        <label>
          Username
          <input name="username" autoComplete="username" autoCapitalize="none" required autoFocus />
        </label>

        <label>
          Password
          <input name="password" type="password" autoComplete="current-password" required />
        </label>

        {error && (
          <p role="alert" className="text-[var(--high)]">
            {error}
          </p>
        )}

        <button className="primary-button" disabled={busy}>
          {busy ? "Logging in…" : "Log in"}
        </button>
      </form>
    </main>
  );
}
