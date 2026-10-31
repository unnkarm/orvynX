import type { ReactNode } from "react";

export default function PageHead({
  title,
  intro,
  action,
}: {
  title: string;
  intro?: string;
  action?: ReactNode;
}) {
  return (
    <header className="page-head">
      <div className="row between">
        <h1 style={{ fontSize: "clamp(1.9rem, 3.4vw, 2.7rem)" }}>{title}</h1>
        {action}
      </div>
      {intro && <p>{intro}</p>}
    </header>
  );
}
