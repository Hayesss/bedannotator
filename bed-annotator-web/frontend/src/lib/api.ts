import type {
  AnnotationReference,
  FileKind,
  JobCreateInput,
  JobPreview,
  JobRecord,
  UploadedFile,
  UserSession,
} from "./types";

const API_BASE = normalizeApiBase(import.meta.env.VITE_API_BASE);

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

function normalizeApiBase(value: string | undefined): string {
  if (!value) {
    return "";
  }
  return value.endsWith("/") ? value.slice(0, -1) : value;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
    ...init,
  });

  if (!response.ok) {
    const message = await readErrorMessage(response);
    throw new ApiError(message, response.status);
  }

  return (await response.json()) as T;
}

async function readErrorMessage(response: Response): Promise<string> {
  try {
    const payload = (await response.json()) as { detail?: string };
    return payload.detail ?? `Request failed with status ${response.status}`;
  } catch {
    return `Request failed with status ${response.status}`;
  }
}

export async function login(username: string, password: string): Promise<UserSession> {
  return request<UserSession>("/api/auth/login", {
    method: "POST",
    body: JSON.stringify({ username, password }),
  });
}

export async function logout(): Promise<void> {
  await request<{ status: string }>("/api/auth/logout", {
    method: "POST",
  });
}

export async function me(): Promise<UserSession> {
  return request<UserSession>("/api/auth/me");
}

export async function uploadFile(kind: FileKind, file: File): Promise<UploadedFile> {
  return uploadFileWithProgress(kind, file, () => {});
}

export async function uploadFileWithProgress(
  kind: FileKind,
  file: File,
  onProgress: (percent: number) => void,
): Promise<UploadedFile> {
  const formData = new FormData();
  formData.append("kind", kind);
  formData.append("file", file);

  return await new Promise<UploadedFile>((resolve, reject) => {
    const requestHandle = new XMLHttpRequest();
    requestHandle.open("POST", `${API_BASE}/api/files/upload`);
    requestHandle.withCredentials = true;
    requestHandle.upload.onprogress = (event) => {
      if (!event.lengthComputable) {
        return;
      }

      onProgress(Math.round((event.loaded / event.total) * 100));
    };
    requestHandle.onload = () => {
      if (requestHandle.status >= 200 && requestHandle.status < 300) {
        onProgress(100);
        resolve(JSON.parse(requestHandle.responseText) as UploadedFile);
        return;
      }

      reject(new ApiError(readXhrErrorMessage(requestHandle), requestHandle.status));
    };
    requestHandle.onerror = () => {
      reject(new ApiError("Upload failed", 0));
    };
    requestHandle.send(formData);
  });
}

function readXhrErrorMessage(requestHandle: XMLHttpRequest): string {
  try {
    const payload = JSON.parse(requestHandle.responseText) as { detail?: string };
    return payload.detail ?? `Request failed with status ${requestHandle.status}`;
  } catch {
    return `Request failed with status ${requestHandle.status}`;
  }
}

export async function listAnnotationReferences(): Promise<AnnotationReference[]> {
  return request<AnnotationReference[]>("/api/annotation-references");
}

export async function createJob(input: JobCreateInput): Promise<JobRecord> {
  return request<JobRecord>("/api/jobs", {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export async function listJobs(): Promise<JobRecord[]> {
  return request<JobRecord[]>("/api/jobs");
}

export async function getJob(jobId: number): Promise<JobRecord> {
  return request<JobRecord>(`/api/jobs/${jobId}`);
}

export async function getJobPreview(jobId: number): Promise<JobPreview> {
  return request<JobPreview>(`/api/jobs/${jobId}/preview`);
}
