import { useState, useEffect } from "react";
import { useParams, Link } from "react-router";
import { api } from "../api/client";
import type { FileDetail as FileDetailType, ChunksResponse } from "../types";
import { FileDetail } from "../components/FileDetail";
import { ChunkList } from "../components/ChunkList";
import { Loading, ErrorBox } from "../components/StatusBadge";

export function FilePage() {
  const params = useParams();
  // Relative path from KB root: "msdoc.docx" or "subdir1/file.txt"
  const relativePath = params["*"] ?? "";

  const [file, setFile] = useState<FileDetailType | null>(null);
  const [chunks, setChunks] = useState<ChunksResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!relativePath) return;
    setLoading(true);
    setError(null);

    Promise.all([api.getFile(relativePath), api.getChunks(relativePath)])
      .then(([f, c]) => {
        setFile(f);
        setChunks(c);
      })
      .catch((e: Error) => setError(e.message))
      .finally(() => setLoading(false));
  }, [relativePath]);

  return (
    <>
      <div className="breadcrumb" style={{ marginBottom: 16 }}>
        <Link to="/">← Back</Link>
      </div>
      {loading && <Loading />}
      {error && <ErrorBox message={error} />}
      {file && !loading && <FileDetail file={file} />}
      {chunks && chunks.chunks.length > 0 && (
        <ChunkList chunks={chunks.chunks} />
      )}
    </>
  );
}
