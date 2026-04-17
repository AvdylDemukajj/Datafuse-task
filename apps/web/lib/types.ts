export type JobStatus = "queued" | "running" | "succeeded" | "failed";

export type JobTask = {
  taskId: string;
  index: number;
  status: string;
  output?: number | null;
  error?: string | null;
};

export type JobStatusResponse = {
  jobId: string;
  status: JobStatus;
  submittedAt: string;
  startedAt?: string | null;
  completedAt?: string | null;
  progress: { total: number; completed: number };
  result?: { items: number[]; sum: number } | null;
  error?: string | null;
  tasks?: JobTask[];
};
