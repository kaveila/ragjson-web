export interface Subdir {
  name: string;
  tracked: boolean;
}

export interface FileEntry {
  name: string;
  status: string;
  chunks: number;
  indexed: boolean;
  tracked: boolean;
}

export interface DirectoryResponse {
  path: string;
  subdirs: Subdir[];
  files: FileEntry[];
}

export interface FileDetail {
  file_name: string;
  dir: string;
  status: string;
  md5_hash: string;
  size_bytes: number;
  chunk_count: number;
  overlap_size: number;
  embedding_model: string;
  dimension: number;
  indexed: boolean;
}

export interface Chunk {
  index: number;
  content: string;
  content_hash: string;
  overlap_size: number;
  embedded: boolean;
}

export interface ChunksResponse {
  file_name: string;
  chunk_count: number;
  chunks: Chunk[];
}

export interface QueryResult {
  source: string;
  content: string;
  score: number | null;
}

export interface QueryResponse {
  query: string;
  count: number;
  results: QueryResult[];
}

export interface HealthResponse {
  status: string;
  mcp_connected: boolean;
}
