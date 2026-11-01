"use client";

import { useEffect, useMemo, useState } from "react";
import PageHead from "@/components/PageHead";
import { currentAthlete, opportunities as seedOpps } from "@/lib/mock";
import type { Opportunity, OpportunityType } from "@/lib/types";

const TYPES: ("All" | OpportunityType)[] = [
  "All", "Trial", "Academy admission", "Club recruitment", "Tournament", "Scholarship", "Sponsorship",
];

export default function Opportunities() {
  const [oppsList, setOppsList] = useState<Opportunity[]>(seedOpps);
  const [type, setType] = useState<(typeof TYPES)[number]>("All");
  const [applied, setApplied] = useState<Set<string>>(new Set());

  useEffect(() => {
    try {
      const stored = localStorage.getItem("orvyn.applied_opportunities");
      if (stored) setApplied(new Set(JSON.parse(stored)));
    } catch {}

    const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    fetch(`${base}/api/v1/opportunities`)
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data && Array.isArray(data) && data.length > 0) {
          setOppsList(data);
        }
      })
      .catch(() => {});
  }, []);

  async function handleApply(oppId: string) {
    setApplied((prev) => {
      const next = new Set(prev).add(oppId);
      try {
        localStorage.setItem("orvyn.applied_opportunities", JSON.stringify(Array.from(next)));
      } catch {}
      return next;
    });

    try {
      const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
      await fetch(`${base}/api/v1/opportunities/${oppId}/apply?athlete_slug=${currentAthlete.slug}`, {
        method: "POST",
      });
    } catch {}
  }

  // Sponsorships are listed manually and only shown once reviewed.
  const list = useMemo(
    () =>
      oppsList
        .filter((o) => o.reviewed)
        .filter((o) => type === "All" || o.type === type)
        .sort((a, b) => a.deadline.localeCompare(b.deadline)),
    [oppsList, type],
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
                  onClick={() => handleApply(o.id)}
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
