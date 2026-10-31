"use client";

import { useMemo, useState } from "react";
import PageHead from "@/components/PageHead";
import { opportunities } from "@/lib/mock";
import type { OpportunityType } from "@/lib/types";

const TYPES: ("All" | OpportunityType)[] = [
  "All", "Trial", "Academy admission", "Club recruitment", "Tournament", "Scholarship", "Sponsorship",
];

export default function Opportunities() {
  const [type, setType] = useState<(typeof TYPES)[number]>("All");
  const [applied, setApplied] = useState<Set<string>>(new Set());

  // Sponsorships are listed manually and only shown once reviewed.
  const list = useMemo(
    () =>
      opportunities
        .filter((o) => o.reviewed)
        .filter((o) => type === "All" || o.type === type)
        .sort((a, b) => a.deadline.localeCompare(b.deadline)),
    [type],
  );

  return (
    <>
      <PageHead
        title="Opportunities"
        intro="Trials, academy places, club recruitment, tournaments, scholarships and sponsorships. Sorted by closing date."
      />
      <div className="chips" role="group" aria-label="Filter by type" style={{ marginBottom: "1.25rem" }}>
        {TYPES.map((t) => (
          <button key={t} className="chip" aria-pressed={type === t} onClick={() => setType(t)}>{t}</button>
        ))}
      </div>

      <div className="stack">
        {list.length === 0 && (
          <div className="panel"><strong>No open listings of this type.</strong><p className="muted">Check again soon or choose another type.</p></div>
        )}
        {list.map((o) => {
          const done = applied.has(o.id);
          return (
            <article key={o.id} className="panel opp">
              <div className="row between">
                <div className="row" style={{ gap: ".5rem" }}>
                  <span className="tag stump">{o.type}</span>
                  <span className="muted small">Closes {o.deadline}</span>
                </div>
                <button
                  className={done ? "btn small secondary" : "btn small seam"}
                  disabled={done}
                  onClick={() => setApplied((s) => new Set(s).add(o.id))}
                >
                  {done ? "Applied" : "Apply"}
                </button>
              </div>
              <h3>{o.title}</h3>
              <div className="muted small">{o.organization} · {o.location}</div>
              <p style={{ maxWidth: "66ch" }}>{o.summary}</p>
              <div className="row" style={{ gap: ".4rem" }}>
                {o.ageCategories.map((c) => <span key={c} className="tag plain">{c}</span>)}
              </div>
            </article>
          );
        })}
      </div>
    </>
  );
}
