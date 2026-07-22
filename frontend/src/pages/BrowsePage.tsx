import { useState, useEffect } from "react";
import { useParams } from "react-router";
import { api } from "../api/client";
import type { DirectoryResponse } from "../types";
import { Breadcrumb } from "../components/Breadcrumb";
import { DirectoryList } from "../components/DirectoryList";
import { Loading, ErrorBox } from "../components/StatusBadge";

export function BrowsePage() {
  const params = useParams();
  // Relative path from KB root: "" at root, "subdir1" in a subdir
  const relativePath = params["*"] ?? "";

  const [data, setData] = useState<DirectoryResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    setError(null);
    api
      .listDirectory(relativePath || ".")
      .then(setData)
      .catch((e: Error) => setError(e.message))
      .finally(() => setLoading(false));
  }, [relativePath]);

  // Link prefix: "" at root, "/subdir1" when inside
  const linkPrefix = relativePath ? `/${relativePath}` : "";

  return (
    <>
      <h1>Knowledge Base</h1>
      <Breadcrumb relativePath={relativePath} />
      {loading && <Loading />}
      {error && <ErrorBox message={error} />}
      {data && !loading && (
        <DirectoryList
          subdirs={data.subdirs}
          files={data.files}
          linkPrefix={linkPrefix}
        />
      )}
    </>
  );
}
