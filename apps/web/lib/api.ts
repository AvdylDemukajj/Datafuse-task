import type { JobStatusResponse } from "@/lib/types";

function apiBaseUrl(): string {
  const raw = process.env.NEXT_PUBLIC_API_BASE_URL ?? "";
  const base = raw.trim().replace(/\/+$/, "");
  if (!base) {
    throw new Error(
      "NEXT_PUBLIC_API_BASE_URL is not set. Configure it for your environment (e.g. http://localhost:8000).",
    );
  }
  return base;
}

export async function createJob(payload: {
  numbers: number[];
  operation: "square" | "double";
}): Promise<{ jobId: string }> {
  const response = await fetch(`${apiBaseUrl()}/api/v1/jobs`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(`createJob failed: ${response.status} ${detail}`);
  }

  return response.json() as Promise<{ jobId: string }>;
}

export async function getJob(jobId: string): Promise<JobStatusResponse> {
  const response = await fetch(`${apiBaseUrl()}/api/v1/jobs/${encodeURIComponent(jobId)}`, {
    cache: "no-store",
  });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(`getJob failed: ${response.status} ${detail}`);
  }

  return response.json() as Promise<JobStatusResponse>;
}
