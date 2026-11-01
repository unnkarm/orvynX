"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import PageHead from "@/components/PageHead";
import Avatar from "@/components/Avatar";
import { activeSport } from "@/lib/cricket";
import { athletes } from "@/lib/mock";
import type { AgeCategory, PlayingLevel } from "@/lib/types";

const AGE_CATS: AgeCategory[] = ["Under 14", "Under 16", "Under 19", "Under 23", "Senior"];
const LEVELS: PlayingLevel[] = ["School", "Club", "District", "State", "Academy", "Professional"];

const SORTS = {
  runs: { label: "Runs", get: (a: (typeof athletes)[number]) => a.stats.runs },
  battingAvg: { label: "Batting average", get: (a: (typeof athletes)[number]) => a.stats.battingAvg },
  strikeRate: { label: "Strike rate", get: (a: (typeof athletes)[number]) => a.stats.strikeRate },
  wickets: { label: "Wickets", get: (a: (typeof athletes)[number]) => a.stats.wickets },
  followers: { label: "Followers", get: (a: (typeof athletes)[number]) => a.followers },
} as const;
type SortKey = keyof typeof SORTS;

const initial = {
  q: "", role: "", batting: "", bowling: "", age: "", level: "", tournament: "",
  minRuns: "", minWickets: "", verifiedOnly: false,
};

export default function Discover() {
  const [f, setF] = useState(initial);
  const [sort, setSort] = useState<SortKey>("runs");
  const set = <K extends keyof typeof initial>(k: K, v: (typeof initial)[K]) => setF((p) => ({ ...p, [k]: v }));

  const batting = activeSport.styleGroups.find((g) => g.key === "battingStyle")!;
  const bowling = activeSport.styleGroups.find((g) => g.key === "bowlingStyle")!;
  const tournaments = useMemo(() => Array.from(new Set(athletes.flatMap((a) => a.tournaments))).sort(), []);

  const [athletesList, setAthletesList] = useState(athletes);
  const [shortlisted, setShortlisted] = useState<Set<string>>(new Set());

  // Load live athlete records from backend or use mock data
  useEffect(() => {
    try {
      const stored = localStorage.getItem("orvyn.shortlist");
      if (stored) setShortlisted(new Set(JSON.parse(stored)));
    } catch {}

    const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    fetch(`${base}/api/v1/athletes`)
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data && Array.isArray(data) && data.length > 0) {
          setAthletesList(data);
        }
      })
      .catch(() => {
        /* backend offline, mock used */
      });
  }, []);

  function toggleShortlist(slug: string) {
    setShortlisted((prev) => {
      const next = new Set(prev);
      if (next.has(slug)) next.delete(slug);
      else next.add(slug);
      try {
        localStorage.setItem("orvyn.shortlist", JSON.stringify(Array.from(next)));
      } catch {}
      return next;
    });
  }

  const results = useMemo(() => {
    const q = f.q.trim().toLowerCase();
    return athletesList
      .filter((a) => !q || a.location.toLowerCase().includes(q) || a.name.toLowerCase().includes(q))
      .filter((a) => !f.role || a.role === f.role)
      .filter((a) => !f.batting || a.battingStyle === f.batting)
      .filter((a) => !f.bowling || a.bowlingStyle === f.bowling)
      .filter((a) => !f.age || a.ageCategory === f.age)
      .filter((a) => !f.level || a.level === f.level)
      .filter((a) => !f.tournament || a.tournaments.includes(f.tournament))
      .filter((a) => !f.minRuns || a.stats.runs >= Number(f.minRuns))
      .filter((a) => !f.minWickets || a.stats.wickets >= Number(f.minWickets))
      .filter((a) => !f.verifiedOnly || a.achievements.some((x) => x.verified))
      .sort((a, b) => SORTS[sort].get(b) - SORTS[sort].get(a));
  }, [athletesList, f, sort]);

  const select = (label: string, key: keyof typeof initial, options: string[]) => (
    <label className="field">
      <span>{label}</span>
      <select value={f[key] as string} onChange={(e) => set(key, e.target.value as never)}>
        <option value="">Any</option>
        {options.map((o) => <option key={o}>{o}</option>)}
      </select>
    </label>
  );

  return (
    <>
      <PageHead
        title="Discover athletes"
        intro="Filter and sort by the fields on each profile. Results are ordered only by the statistic you choose."
      />
      <div className="split">
        <form className="panel filters" aria-label="Athlete filters" onSubmit={(e) => e.preventDefault()}>
          <label className="field">
            <span>Name or location</span>
            <input type="search" value={f.q} onChange={(e) => set("q", e.target.value)} placeholder="e.g. Kolkata" />
          </label>
          {select("Role", "role", activeSport.roles)}
          {select(batting.label, "batting", batting.options)}
          {select(bowling.label, "bowling", bowling.options)}
          {select("Age category", "age", AGE_CATS)}
          {select("Playing level", "level", LEVELS)}
          {select("Tournament", "tournament", tournaments)}
          <div className="grid-2">
            <label className="field">
              <span>Min. runs</span>
              <input type="number" min={0} value={f.minRuns} onChange={(e) => set("minRuns", e.target.value)} />
            </label>
            <label className="field">
              <span>Min. wickets</span>
              <input type="number" min={0} value={f.minWickets} onChange={(e) => set("minWickets", e.target.value)} />
            </label>
          </div>
          <label className="row" style={{ flexWrap: "nowrap" }}>
            <input type="checkbox" checked={f.verifiedOnly} onChange={(e) => set("verifiedOnly", e.target.checked)} style={{ width: 20, height: 20 }} />
            <span>Has a verified achievement</span>
          </label>
          <button type="button" className="btn secondary small" onClick={() => setF(initial)}>Clear filters</button>
        </form>

        <section aria-labelledby="results" className="stack">
          <div className="row between">
            <h2 id="results" style={{ fontSize: "1.2rem" }} aria-live="polite">
              {results.length} of {athletes.length} athletes
            </h2>
            <label className="row" style={{ gap: ".5rem" }}>
              <span className="small">Sort by</span>
              <select value={sort} onChange={(e) => setSort(e.target.value as SortKey)} style={{ width: "auto" }}>
                {(Object.keys(SORTS) as SortKey[]).map((k) => <option key={k} value={k}>{SORTS[k].label} (high to low)</option>)}
              </select>
            </label>
          </div>

          {results.length === 0 && (
            <div className="panel">
              <strong>No athletes match these filters.</strong>
              <p className="muted">Remove a filter or lower the minimum statistics to widen the search.</p>
            </div>
          )}

          {results.map((a) => {
            const verified = a.achievements.filter((x) => x.verified).length;
            return (
              <article key={a.slug} className="result">
                <Avatar name={a.name} />
                <div style={{ minWidth: 0 }}>
                  <Link href={`/athletes/${a.slug}`} style={{ fontWeight: 700, fontSize: "1.05rem" }}>{a.name}</Link>
                  <div className="muted small">
                    {a.role} · {a.ageCategory} · {a.location} · {a.level}
                  </div>
                  <div className="small">
                    {a.stats.runs} runs, avg {a.stats.battingAvg}, SR {a.stats.strikeRate}
                    {a.stats.wickets > 0 && <>, {a.stats.wickets} wickets, econ {a.stats.economy}</>}
                  </div>
                  <div className="row" style={{ gap: ".4rem", marginTop: ".35rem" }}>
                    <span className="tag plain">{a.battingStyle}</span>
                    {a.bowlingStyle !== "Does not bowl" && <span className="tag plain">{a.bowlingStyle}</span>}
                    {verified > 0 && <span className="tag">{verified} verified</span>}
                  </div>
                </div>
                <div className="row">
                  <button
                    className={shortlisted.has(a.slug) ? "btn small" : "btn small secondary"}
                    onClick={() => toggleShortlist(a.slug)}
                    aria-pressed={shortlisted.has(a.slug)}
                  >
                    {shortlisted.has(a.slug) ? "Shortlisted" : "Shortlist"}
                  </button>
                </div>
              </article>
            );
          })}
        </section>
      </div>
    </>
  );
}
