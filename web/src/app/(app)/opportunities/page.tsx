"use client";

import { useEffect, useMemo, useState } from "react";
import PageHead from "@/components/PageHead";
import { api } from "@/lib/api";
import { useSession } from "@/lib/session";
import type { ApplicationRecord, Opportunity, OpportunityType } from "@/lib/types";

const TYPES: ("All" | OpportunityType)[] = [
  "All", "Trial", "Academy admission", "Club recruitment", "Tournament", "Scholarship", "Sponsorship",
];

export default function Opportunities() {
  const { session } = useSession();
  const [oppsList, setOppsList] = useState<Opportunity[]>([]);
  const [type, setType] = useState<(typeof TYPES)[number]>("All");
  const [query, setQuery] = useState("");
  const [location, setLocation] = useState("");
  const [applied, setApplied] = useState<Set<string>>(new Set());
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState<string | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    const applicationRequest = session?.role === "athlete"
      ? api<ApplicationRecord[]>("/api/v1/opportunities/applications/me")
      : Promise.resolve([]);
    Promise.all([api<Opportunity[]>("/api/v1/opportunities/"), applicationRequest])
      .then(([listings, applications]) => {
        if (!active) return;
        setOppsList(listings);
        setApplied(new Set(applications.map((application) => application.listingId)));
      })
      .catch((err: Error) => {
        if (active) setError(err.message || "Could not load opportunities.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => { active = false; };
  }, [session?.role, session?.token]);

  async function handleApply(oppId: string) {
    if (!session?.token || session.role !== "athlete") {
      setError("Sign in with an athlete account to apply.");
      return;
    }
    setBusyId(oppId);
    setError("");
    try {
      const application = await api<ApplicationRecord>(`/api/v1/opportunities/${encodeURIComponent(oppId)}/apply`, {
        method: "POST",
      });
      setApplied((prev) => new Set(prev).add(application.listingId));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not submit your application.");
    } finally {
      setBusyId(null);
    }
  }

  // Sponsorships are listed manually and only shown once reviewed.
  const list = useMemo(
    () =>
      oppsList
        .filter((o) => o.reviewed)
        .filter((o) => type === "All" || o.type === type)
        .filter((o) => !query.trim() || `${o.title} ${o.organization} ${o.summary}`.toLowerCase().includes(query.trim().toLowerCase()))
        .filter((o) => !location.trim() || o.location.toLowerCase().includes(location.trim().toLowerCase()))
        .sort((a, b) => a.deadline.localeCompare(b.deadline)),
    [oppsList, type, query, location],
  );

  return (
    <>
      <PageHead
        title="Cricket opportunities"
        intro="Find trials, academy admissions, club recruitment and selection events, with closing dates and application status."
      />
      <div className="panel row" style={{ marginBottom: "1.25rem", alignItems: "end" }}>
        <label className="field" style={{ flex: "1 1 260px" }}>
          <span>Search</span>
          <input type="search" value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Role, organisation or opportunity" />
        </label>
        <label className="field" style={{ flex: "1 1 220px" }}>
          <span>Location</span>
          <input type="search" value={location} onChange={(e) => setLocation(e.target.value)} placeholder="City or state" />
        </label>
        {(query || location || type !== "All") && (
          <button type="button" className="btn small secondary" onClick={() => { setQuery(""); setLocation(""); setType("All"); }}>
            Clear
          </button>
        )}
      </div>
      <div className="chips" role="group" aria-label="Filter by type" style={{ marginBottom: "1.25rem" }}>
        {TYPES.map((t) => (
          <button key={t} className="chip" aria-pressed={type === t} onClick={() => setType(t)}>{t}</button>
        ))}
      </div>

      <div className="stack">
        {error && <p className="caveat" role="alert">{error}</p>}
        {loading && <p className="muted" role="status">Loading opportunities…</p>}
        {list.length === 0 && (
          !loading && !error && <div className="panel"><strong>No open listings of this type.</strong><p className="muted">Check again soon or choose another type.</p></div>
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
                  disabled={done || busyId === o.id || session?.role !== "athlete"}
                  onClick={() => handleApply(o.id)}
                  title={session?.role === "athlete" ? undefined : "Sign in as an athlete to apply"}
                >
                  {busyId === o.id ? "Applying…" : done ? "Applied" : "Apply"}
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
