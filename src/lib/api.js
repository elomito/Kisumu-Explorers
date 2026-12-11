const API = import.meta.env.VITE_API_URL ?? "http://localhost:8000/api";

export class ApiError extends Error {
  constructor(status, details) {
    super(`Request failed: ${status}`);
    this.status = status;
    this.details = details; // field errors from the backend, if any
  }
}

export async function getJSON(path, options) {
  const res = await fetch(`${API}${path}`, options);
  if (!res.ok) throw new ApiError(res.status);
  return res.json();
}

export async function postJSON(path, body) {
  const res = await fetch(`${API}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new ApiError(res.status, await res.json().catch(() => null));
  return res.json();
}
