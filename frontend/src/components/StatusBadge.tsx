import type { ReactNode } from "react";

export function StatusBadge({ status }: { status: string }) {
  const cls = `badge badge-${status.toLowerCase()}`;
  return <span className={cls}>{status}</span>;
}

export function BoolBadge({
  value,
  yesLabel = "Yes",
  noLabel = "No",
}: {
  value: boolean;
  yesLabel?: string;
  noLabel?: string;
}) {
  return (
    <span className={`badge ${value ? "badge-yes" : "badge-no"}`}>
      {value ? yesLabel : noLabel}
    </span>
  );
}

export function Loading({ children }: { children?: ReactNode }) {
  return <div className="loading">{children ?? "Loading..."}</div>;
}

export function ErrorBox({ message }: { message: string }) {
  return <div className="error">{message}</div>;
}

export function Empty({ children }: { children: ReactNode }) {
  return <div className="empty">{children}</div>;
}
