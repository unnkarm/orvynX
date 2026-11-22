"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import PageHead from "@/components/PageHead";
import Avatar from "@/components/Avatar";
import { activeSport } from "@/lib/cricket";
import { api } from "@/lib/api";
import { useSession } from "@/lib/session";
import type { AgeCategory, Athlete, PlayingLevel, ScoutShortlistItem } from "@/lib/types";

const AGE_CATS: AgeCategory[] = ["Under 14", "Under 16", "Under 19", "Under 23", "Senior"];
const LEVELS: PlayingLevel[] = ["School", "Club", "District", "State", "Academy", "Professional"];

const SORTS = {
  runs: { label: "Runs", get: (a: Athlete) => a.stats.runs },
  battingAvg: { label: "Batting average", get: (a: Athlete) => a.stats.battingAvg },
  strikeRate: { label: "Strike rate", get: (a: Athlete) => a.stats.strikeRate },
  wickets: { label: "Wickets", get: (a: Athlete) => a.stats.wickets },
  followers: { label: "Followers", get: (a: Athlete) => a.followers },
} as const;
type SortKey = keyof typeof SORTS;

const initial = {
  q: "", role: "", batting: "", bowling: "", age: "", level: "", tournament: "",
  minRuns: "", minWickets: "", verifiedOnly: false,
};

export default function Discover() {
  const { session } = useSession();
  const [f, setF] = useState(initial);
  const [sort, setSort] = useState<SortKey>("runs");
  const set = <K extends keyof typeof initial>(k: K, v: (typeof initial)[K]) => setF((p) => ({ ...p, [k]: v }));

  const batting = activeSport.styleGroups.find((g) => g.key === "battingStyle")!;
  const bowling = activeSport.styleGroups.find((g) => g.key === "bowlingStyle")!;
  const [athletesList, setAthletesList] = useState<Athlete[]>([]);
  const [shortlisted, setShortlisted] = useState<Set<string>>(new Set());
  const [loading, setLoading] = useState(true);
  const [busySlug, setBusySlug] = useState<string | null>(null);
  const [error, setError] = useState("");
  const canShortlist = session?.role === "scout" || session?.role === "coach" || session?.role === "admin";
  const tournaments = useMemo(() => Array.from(new Set(athletesList.flatMap((a) => a.tournaments))).sort(), [athletesList]);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    Promise.all([
      api<Athlete[]>("/api/v1/athletes/"),
      canShortlist ? api<ScoutShortlistItem[]>("/api/v1/scouts/shortlist") : Promise.resolve([]),
    ])
      .then(([profiles, shortlist]) => {
        if (!active) return;
        setAthletesList(profiles);
        setShortlisted(new Set(shortlist.map((item) => item.athlete_slug)));
      })
      .catch((err: Error) => {
        if (active) setError(err.message || "Could not load athletes.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => { active = false; };
  }, [canShortlist, session?.token, session?.userId]);

  async function toggleShortlist(slug: string) {
    if (!canShortlist) return;
    setBusySlug(slug);
    setError("");
    try {
      if (shortlisted.has(slug)) {
        await api(`/api/v1/scouts/shortlist/${encodeURIComponent(slug)}`, { method: "DELETE" });
        setShortlisted((prev) => {
          const next = new Set(prev);
          next.delete(slug);
          return next;
        });
      } else {
        await api(`/api/v1/scouts/shortlist/${encodeURIComponent(slug)}`, { method: "POST" });
        setShortlisted((prev) => new Set(prev).add(slug));
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not update your shortlist.");
    } finally {
      setBusySlug(null);
    }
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
              {results.length} of {athletesList.length} athletes
            </h2>
            <label className="row" style={{ gap: ".5rem" }}>
              <span className="small">Sort by</span>
              <select value={sort} onChange={(e) => setSort(e.target.value as SortKey)} style={{ width: "auto" }}>
                {(Object.keys(SORTS) as SortKey[]).map((k) => <option key={k} value={k}>{SORTS[k].label} (high to low)</option>)}
              </select>
            </label>
          </div>

          {error && <p className="caveat" role="alert">{error}</p>}
          {loading && <p className="muted" role="status">Loading athletes…</p>}
          {!loading && !error && athletesList.length === 0 && (
            <div className="panel"><strong>No athlete profiles are available yet.</strong></div>
          )}
          {results.length === 0 && (
            !loading && athletesList.length > 0 && <div className="panel">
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
                    disabled={!canShortlist || busySlug === a.slug}
                    aria-pressed={shortlisted.has(a.slug)}
                    title={canShortlist ? undefined : "Sign in as a scout or coach to manage shortlists"}
                  >
                    {busySlug === a.slug ? "Saving…" : shortlisted.has(a.slug) ? "Shortlisted" : "Shortlist"}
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
