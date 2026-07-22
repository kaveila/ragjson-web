import type { FileDetail as FileDetailType } from "../types";
import { StatusBadge, BoolBadge } from "./StatusBadge";

export function FileDetail({ file }: { file: FileDetailType }) {
  return (
    <div className="card">
      <h2>📄 {file.file_name}</h2>
      <dl className="meta-grid">
        <dt>Status</dt>
        <dd><StatusBadge status={file.status} /></dd>

        <dt>Directory</dt>
        <dd>{file.dir}</dd>

        <dt>MD5 Hash</dt>
        <dd><code>{file.md5_hash}</code></dd>

        <dt>Size</dt>
        <dd>{formatBytes(file.size_bytes)}</dd>

        <dt>Chunks</dt>
        <dd>{file.chunk_count}</dd>

        <dt>Overlap</dt>
        <dd>{file.overlap_size} chars</dd>

        <dt>Embedding Model</dt>
        <dd>{file.embedding_model}</dd>

        <dt>Dimension</dt>
        <dd>{file.dimension}</dd>

        <dt>Indexed</dt>
        <dd><BoolBadge value={file.indexed} yesLabel="Indexed" noLabel="Not indexed" /></dd>
      </dl>
    </div>
  );
}

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}
