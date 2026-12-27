// Every call to Django goes through here. How to use it: docs/api.md

export class ApiError extends Error {
  constructor(status, message, fields = {}) {
    super(message);
    this.status = status;
    // The message for each wrong field, for example { title: "This field cannot be blank." }
    this.fields = fields;
  }
}

function csrfToken() {
  return document.cookie.match(/(?:^|; )csrftoken=([^;]+)/)?.[1];
}

/** api("/risks"), or api("/risks", { method: "POST", body: { title: "Paid twice" } }) */
export async function api(path, { method = "GET", body } = {}) {
  const headers = {};
  let response;

  try {
    if (method !== "GET") {
      if (!csrfToken()) await fetch("/api/auth/csrf");
      headers["X-CSRFToken"] = csrfToken() ?? "";
    }
    // For a file upload the browser sets the content type itself.
    if (body && !(body instanceof FormData)) {
      headers["Content-Type"] = "application/json";
      body = JSON.stringify(body);
    }
    response = await fetch(`/api${path}`, { method, headers, body });
  } catch {
    throw new ApiError(0, "Can't reach the server. Check your connection and try again.");
  }

  if (response.status === 204) return null;
  const data = await response.json().catch(() => null);
  if (response.ok) return data;

  if (response.status === 401 && path !== "/auth/login") {
    window.location.replace("/login");
    return new Promise(() => {}); // The page is closing, so nothing should happen after this.
  }
  throw toError(response.status, data?.detail);
}

function toError(status, detail) {
  if (status === 403) return new ApiError(status, "You don't have permission to do this.");
  if (status === 404) return new ApiError(status, "Not found.");
  if (status >= 500) return new ApiError(status, "Something went wrong. Please try again.");
  if (!Array.isArray(detail)) return new ApiError(status, detail ?? "Something went wrong.");

  const fields = {};
  const messages = [];
  for (const { loc, msg } of detail) {
    const field = loc.findLast((part) => typeof part === "string");
    const text = msg.endsWith(".") ? msg : `${msg}.`;
    if (field) fields[field] = fields[field] ? `${fields[field]} ${text}` : text;
    messages.push(field ? `${field.replaceAll("_", " ")}: ${text}` : text);
  }
  return new ApiError(status, messages.join(" "), fields);
}
