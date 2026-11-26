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
  minRuns: "", minWickets: "", verifiedOnly: false, footageOnly: false, seekingOnly: false, recentOnly: false,
};

const STATE_CENTERS: Record<string, [number, number]> = {
  "Jammu and Kashmir": [75.3, 33.7], "Himachal Pradesh": [77.2, 31.7], Punjab: [75.3, 31.1],
  Haryana: [76.1, 29.2], Delhi: [77.1, 28.6], Uttarakhand: [79.0, 30.1], Rajasthan: [73.8, 26.8],
  "Uttar Pradesh": [80.8, 26.8], Bihar: [85.3, 25.9], Sikkim: [88.5, 27.5], Assam: [92.9, 26.2],
  "West Bengal": [87.9, 23.2], Jharkhand: [85.3, 23.6], Odisha: [85.1, 20.5], Chhattisgarh: [82.0, 21.3],
  "Madhya Pradesh": [78.7, 23.5], Gujarat: [71.5, 22.3], Maharashtra: [75.7, 19.7],
  Goa: [74.0, 15.3], Telangana: [79.0, 18.1], "Andhra Pradesh": [79.7, 15.9],
  Karnataka: [76.0, 15.0], Kerala: [76.3, 10.5], "Tamil Nadu": [78.6, 11.0],
};

function stateFromLocation(location: string): string | null {
  const state = location.split(",").pop()?.trim();
  return state && STATE_CENTERS[state] ? state : null;
}

function mapPoint(state: string): [number, number] {
  const [longitude, latitude] = STATE_CENTERS[state];
  return [26 + ((longitude - 68) / 30) * 348, 28 + ((37 - latitude) / 31) * 410];
}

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
  const canEvaluate = canShortlist || session?.role === "organization";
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
      .filter((a) => !f.footageOnly || Boolean(a.analyses?.length || a.media?.some((item) => item.mediaType === "video")))
      .filter((a) => !f.seekingOnly || a.openToOpportunities)
      .filter((a) => !f.recentOnly || Boolean(a.recentMatchDate && Date.now() - new Date(a.recentMatchDate).getTime() <= 60 * 86400000))
      .sort((a, b) => SORTS[sort].get(b) - SORTS[sort].get(a));
  }, [athletesList, f, sort]);

  const regions = useMemo(() => {
    const counts = new Map<string, number>();
    for (const athlete of results) {
      const state = stateFromLocation(athlete.location);
      if (state) counts.set(state, (counts.get(state) || 0) + 1);
    }
    return [...counts.entries()].map(([state, count]) => ({ state, count, point: mapPoint(state) }));
  }, [results]);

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
        title="Cricket talent discovery"
        action={
          <Link href="/profile" className="btn small secondary">
            View my profile
          </Link>
        }
        intro="Search verified cricket profiles by role, location, playing level and performance evidence."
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
          <label className="row" style={{ flexWrap: "nowrap" }}>
            <input type="checkbox" checked={f.footageOnly} onChange={(e) => set("footageOnly", e.target.checked)} style={{ width: 20, height: 20 }} />
            <span>Has match or analysis footage</span>
          </label>
          {canEvaluate && (
            <>
              <label className="row" style={{ flexWrap: "nowrap" }}>
                <input type="checkbox" checked={f.seekingOnly} onChange={(e) => set("seekingOnly", e.target.checked)} style={{ width: 20, height: 20 }} />
                <span>Seeking opportunities</span>
              </label>
              <label className="row" style={{ flexWrap: "nowrap" }}>
                <input type="checkbox" checked={f.recentOnly} onChange={(e) => set("recentOnly", e.target.checked)} style={{ width: 20, height: 20 }} />
                <span>Recent recorded match (60 days)</span>
              </label>
            </>
          )}
          <button type="button" className="btn secondary small" onClick={() => setF(initial)}>Clear filters</button>
        </form>

        <section aria-labelledby="results" className="stack">
          {canEvaluate && (
            <section className="panel stack" aria-labelledby="radar-heading">
              <div className="row between">
                <div>
                  <h2 id="radar-heading" style={{ fontSize: "1.2rem" }}>Regional talent radar</h2>
                  <p className="muted small">Approximate state-level distribution from profiles visible to your account.</p>
                </div>
                <span className="tag plain">{regions.reduce((total, region) => total + region.count, 0)} players mapped</span>
              </div>
              <svg viewBox="0 0 400 460" role="img" aria-label="Approximate map of athlete profile counts by Indian state" style={{ width: "100%", maxHeight: 420, background: "var(--panel-hover)", borderRadius: 8 }}>
                <path d="M92 29 L141 34 L180 51 L216 68 L249 80 L276 106 L306 123 L294 153 L313 174 L291 201 L279 228 L256 256 L248 289 L226 316 L218 351 L198 379 L186 414 L169 388 L159 353 L139 330 L126 302 L105 280 L88 246 L70 222 L62 188 L67 157 L77 129 L70 100 L83 73 Z" fill="#e0ebe3" stroke="#91a69a" strokeWidth="2" />
                {regions.map(({ state, count, point: [x, y] }) => (
                  <g key={state} role="button" tabIndex={0} aria-label={`${state}: ${count} players`} onClick={() => set("q", state)} onKeyDown={(event) => { if (event.key === "Enter" || event.key === " ") set("q", state); }}>
                    <circle cx={x} cy={y} r={Math.min(16, 7 + Math.log2(count) * 2)} fill="#2c6a4d" fillOpacity=".85" stroke="white" strokeWidth="2" />
                    <title>{state}: {count} players — approximate state center</title>
                  </g>
                ))}
              </svg>
              <div className="row" style={{ gap: ".4rem", flexWrap: "wrap" }}>
                {regions.map((region) => (
                  <button type="button" key={region.state} className="tag plain" onClick={() => set("q", region.state)}>{region.state} · {region.count}</button>
                ))}
              </div>
              <p className="muted small">Map markers use state centers only; precise coordinates are neither collected nor displayed. Match recency appears only for records athletes chose to share with eligible evaluator accounts.</p>
            </section>
          )}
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
                  {a.currentTeam && <div className="muted small">{a.currentTeam}</div>}
                  <div className="small">
                    {a.stats.runs} runs, avg {a.stats.battingAvg}, SR {a.stats.strikeRate}
                    {a.stats.wickets > 0 && <>, {a.stats.wickets} wickets, econ {a.stats.economy}</>}
                  </div>
                  <div className="row" style={{ gap: ".4rem", marginTop: ".35rem" }}>
                    <span className="tag plain">{a.battingStyle}</span>
                    {a.bowlingStyle !== "Does not bowl" && <span className="tag plain">{a.bowlingStyle}</span>}
                    {verified > 0 && <span className="tag">{verified} verified</span>}
                    {Boolean(a.analyses?.length || a.media?.some((item) => item.mediaType === "video")) && <span className="tag plain">Footage available</span>}
                    {canEvaluate && a.openToOpportunities && <span className="tag">Seeking opportunities</span>}
                    {canEvaluate && a.recentMatchDate && <span className="tag plain">Match logged {a.recentMatchDate}</span>}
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
