import { Link } from "react-router";
import type { Subdir, FileEntry } from "../types";
import { StatusBadge, BoolBadge, Empty } from "./StatusBadge";

interface DirectoryListProps {
  subdirs: Subdir[];
  files: FileEntry[];
  parentPath: string;
}

export function DirectoryList({ subdirs, files, parentPath }: DirectoryListProps) {
  if (subdirs.length === 0 && files.length === 0) {
    return <Empty>This directory is empty or has no tracked files.</Empty>;
  }

  return (
    <table className="data-table">
      <thead>
        <tr>
          <th>Name</th>
          <th>Type</th>
          <th>Status</th>
          <th>Chunks</th>
          <th>Indexed</th>
        </tr>
      </thead>
      <tbody>
        {subdirs.map((d) => (
          <tr key={d.name}>
            <td>
              <Link to={`/browse${parentPath}/${d.name}`}>📁 {d.name}</Link>
            </td>
            <td>Directory</td>
            <td>{d.tracked && <span className="badge badge-tracked">Tracked</span>}</td>
            <td>—</td>
            <td>—</td>
          </tr>
        ))}
        {files.map((f) => (
          <tr key={f.name}>
            <td>
              <Link to={`/file${parentPath}/${f.name}`}>📄 {f.name}</Link>
            </td>
            <td>File</td>
            <td>
              <StatusBadge status={f.status} />
            </td>
            <td>{f.chunks}</td>
            <td>
              <BoolBadge value={f.indexed} yesLabel="Indexed" noLabel="No" />
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
