import type {
  DirectoryResponse,
  FileDetail,
  ChunksResponse,
  QueryResponse,
  HealthResponse,
} from "../types";

const API_BASE = "/api";

async function fetchJSON<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${url}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const text = await res.text();
    let message: string;
    try {
      const err = JSON.parse(text);
      message = err.detail || err.error?.message || `HTTP ${res.status}`;
    } catch {
      message = text || `HTTP ${res.status}`;
    }
    throw new Error(message);
  }
  return res.json();
}

export const api = {
  listDirectory: (path: string) =>
    fetchJSON<DirectoryResponse>(`/directory/${path}`),

  getFile: (name: string) => fetchJSON<FileDetail>(`/file/${name}`),

  getChunks: (name: string) => fetchJSON<ChunksResponse>(`/chunks/${name}`),

  query: (q: string, topn: number = 5) =>
    fetchJSON<QueryResponse>("/query", {
      method: "POST",
      body: JSON.stringify({ q, topn }),
    }),

  health: () => fetchJSON<HealthResponse>("/health"),
};
