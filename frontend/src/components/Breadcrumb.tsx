import { Link } from "react-router";

interface BreadcrumbProps {
  /** Relative path from KB root, e.g. "" or "subdir1" or "subdir1/sub2" */
  relativePath: string;
}

export function Breadcrumb({ relativePath }: BreadcrumbProps) {
  const parts = relativePath.split("/").filter(Boolean);

  return (
    <div className="breadcrumb">
      <Link to="/">📂</Link>
      {parts.map((part, i) => {
        const linkPath = "/" + parts.slice(0, i + 1).join("/");
        const isLast = i === parts.length - 1;
        return (
          <span key={linkPath}>
            <span> / </span>
            {isLast ? (
              <strong>{part}</strong>
            ) : (
              <Link to={`/browse${linkPath}`}>{part}</Link>
            )}
          </span>
        );
      })}
    </div>
  );
}
