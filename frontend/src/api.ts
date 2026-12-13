import type { Report, Sample } from "./types";

export const MAX_BYTES = 1_000_000; // same limit as the backend

async function handle(res: Response): Promise<Report> {
  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new Error(body?.detail ?? `Request failed (${res.status})`);
  }
  return res.json();
}

export function analyzeFile(file: File): Promise<Report> {
  const form = new FormData();
  form.append("file", file);
  return fetch("/api/analyze", { method: "POST", body: form }).then(handle);
}

export function analyzeText(text: string): Promise<Report> {
  const form = new FormData();
  form.append("text", text);
  return fetch("/api/analyze", { method: "POST", body: form }).then(handle);
}

export function analyzeSample(id: string): Promise<Report> {
  return fetch(`/api/samples/${encodeURIComponent(id)}/analyze`, { method: "POST" }).then(handle);
}

export function listSamples(): Promise<Sample[]> {
  return fetch("/api/samples").then((r) => r.json());
}
