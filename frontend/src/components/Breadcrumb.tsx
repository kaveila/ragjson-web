import { Link } from "react-router";

interface BreadcrumbProps {
  path: string;
}

export function Breadcrumb({ path }: BreadcrumbProps) {
  const parts = path.split("/").filter(Boolean);
  let accumulated = "";

  return (
    <div className="breadcrumb">
      <Link to="/">root</Link>
      {parts.map((part, i) => {
        accumulated += "/" + part;
        const isLast = i === parts.length - 1;
        return (
          <span key={accumulated}>
            <span> / </span>
            {isLast ? (
              <strong>{part}</strong>
            ) : (
              <Link to={`/browse${accumulated}`}>{part}</Link>
            )}
          </span>
        );
      })}
    </div>
  );
}
