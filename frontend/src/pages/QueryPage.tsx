import { useState } from "react";
import { api } from "../api/client";
import type { QueryResponse } from "../types";
import { Loading, ErrorBox, Empty } from "../components/StatusBadge";

export function QueryPage() {
  const [query, setQuery] = useState("");
  const [topn, setTopn] = useState(5);
  const [results, setResults] = useState<QueryResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const res = await api.query(query.trim(), topn);
      setResults(res);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <h1>Semantic Search</h1>
      <form className="query-form" onSubmit={handleSearch}>
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Enter search query..."
        />
        <input
          type="number"
          value={topn}
          min={1}
          max={50}
          onChange={(e) => setTopn(Number(e.target.value))}
          title="Max results"
        />
        <button type="submit" disabled={loading || !query.trim()}>
          {loading ? "Searching…" : "Search"}
        </button>
      </form>

      {loading && <Loading />}
      {error && <ErrorBox message={error} />}
      {results && !loading && (
        <>
          <p style={{ fontSize: 14, color: "var(--text-secondary)", marginBottom: 16 }}>
            Found {results.count} result{results.count !== 1 ? "s" : ""} for &ldquo;{results.query}&rdquo;
          </p>
          {results.results.length === 0 && <Empty>No results found.</Empty>}
          {results.results.map((r, i) => (
            <div key={i} className="result-card">
              <div className="result-source">{r.source?.split("/").pop() ?? ""}</div>
              <div className="result-content">{r.content}</div>
              <div className="result-score">
                Score: {r.score !== null ? r.score.toFixed(4) : "N/A"}
              </div>
            </div>
          ))}
        </>
      )}
    </>
  );
}
