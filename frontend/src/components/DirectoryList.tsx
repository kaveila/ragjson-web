import { Link } from "react-router";
import type { Subdir, FileEntry } from "../types";
import { StatusBadge, BoolBadge, Empty } from "./StatusBadge";

interface DirectoryListProps {
  subdirs: Subdir[];
  files: FileEntry[];
  /** Relative path prefix for links, e.g. "" or "/subdir1" */
  linkPrefix: string;
}

export function DirectoryList({ subdirs, files, linkPrefix }: DirectoryListProps) {
  if (subdirs.length === 0 && files.length === 0) {
    return <Empty>This directory is empty.</Empty>;
  }

  return (
    <table className="data-table">
      <thead>
        <tr>
          <th>Name</th>
          <th>Status</th>
          <th>Chunks</th>
          <th>Indexed</th>
        </tr>
      </thead>
      <tbody>
        {subdirs.map((d) => (
          <tr key={d.name}>
            <td>
              <Link to={`/browse${linkPrefix}/${d.name}`}>📁 {d.name}</Link>
            </td>
            <td>
              <BoolBadge value={d.tracked} yesLabel="Tracked" noLabel="Not tracked" />
            </td>
            <td>—</td>
            <td>—</td>
          </tr>
        ))}
        {files.map((f) => (
          <tr key={f.name} style={!f.tracked ? { opacity: 0.65 } : undefined}>
            <td>
              {f.tracked ? (
                <Link to={`/file${linkPrefix}/${f.name}`}>📄 {f.name}</Link>
              ) : (
                <span>📄 {f.name}</span>
              )}
            </td>
            <td>
              <StatusBadge status={f.status} />
            </td>
            <td>{f.chunks || "—"}</td>
            <td>
              <BoolBadge value={f.indexed} yesLabel="Indexed" noLabel="No" />
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
