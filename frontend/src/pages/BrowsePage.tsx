import { useState, useEffect } from "react";
import { useParams } from "react-router";
import { api } from "../api/client";
import type { DirectoryResponse } from "../types";
import { Breadcrumb } from "../components/Breadcrumb";
import { DirectoryList } from "../components/DirectoryList";
import { Loading, ErrorBox } from "../components/StatusBadge";

const KB_ROOT = "/root/ragjson-data/data";

export function BrowsePage() {
  const params = useParams();
  // params["*"] captures the wildcard part of the route
  const subPath = params["*"] ?? "";
  const fullPath = subPath ? `${KB_ROOT}/${subPath}` : KB_ROOT;

  const [data, setData] = useState<DirectoryResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    setError(null);
    api
      .listDirectory(fullPath)
      .then(setData)
      .catch((e: Error) => setError(e.message))
      .finally(() => setLoading(false));
  }, [fullPath]);

  return (
    <>
      <h1>Knowledge Base</h1>
      <Breadcrumb path={fullPath} />
      {loading && <Loading />}
      {error && <ErrorBox message={error} />}
      {data && !loading && (
        <DirectoryList
          subdirs={data.subdirs}
          files={data.files}
          parentPath={fullPath}
        />
      )}
    </>
  );
}
