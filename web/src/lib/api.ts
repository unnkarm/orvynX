/**
 * Thin client for the FastAPI backend. The prototype pages use mock data
 * from ./mock; as each backend module lands, swap the mock import for the
 * matching call here.
 */
const BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const token = typeof window !== "undefined" ? localStorage.getItem("orvyn.token") : null;
  const authHeaders: Record<string, string> = token ? { Authorization: `Bearer ${token}` } : {};
  
  const headers = {
    "Content-Type": "application/json",
    ...authHeaders,
    ...(init?.headers ?? {}),
  };

  const res = await fetch(`${BASE}${path}`, {
    ...init,
    headers,
  });
  if (!res.ok) {
    let errMsg = `Request to ${path} failed with status ${res.status}`;
    try {
      const errJson = await res.json();
      if (errJson?.detail) errMsg = typeof errJson.detail === "string" ? errJson.detail : JSON.stringify(errJson.detail);
    } catch {}
    throw new Error(errMsg);
  }
  return (await res.json()) as T;
}

export const apiBase = BASE;
