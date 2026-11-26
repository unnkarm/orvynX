"use client";

import { FormEvent, useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import PageHead from "@/components/PageHead";
import { api } from "@/lib/api";
import { useSession } from "@/lib/session";

type ActivityEvent = {
  id: string;
  activity_type: string;
  activity_date: string;
  title: string;
  detail: string;
};

type Over = { over: number; runs: number; wickets: number; boundaries: number; legal_balls: number };
type Match = {
  id: string;
  played_on: string;
  opponent: string;
  competition?: string | null;
  match_format: string;
  innings: Over[];
  runs: number;
  wickets: number;
  boundaries: number;
  legal_balls: number;
};

type Summary = {
  days: number;
  activity_days: number;
  training_sessions: number;
  training_types: Record<string, number>;
  match_days: number;
  matches: number;
  runs_recorded: number;
  video_reviews: number;
  active_month: string | null;
  movement_comparisons: {
    metric_name: string;
    earlier_mean: number;
    latest_mean: number;
    change: number;
    unit: string;
    earlier_samples: number;
    latest_samples: number;
    earlier_date: string;
    latest_date: string;
  }[];
  events: ActivityEvent[];
  matches_data: Match[];
};

type DraftOver = Omit<Over, "over">;

const emptySummary: Summary = {
  days: 90, activity_days: 0, training_sessions: 0, training_types: {}, match_days: 0,
  matches: 0, runs_recorded: 0, video_reviews: 0, active_month: null,
  movement_comparisons: [], events: [], matches_data: [],
};

function localToday() {
  const date = new Date();
  date.setMinutes(date.getMinutes() - date.getTimezoneOffset());
  return date.toISOString().slice(0, 10);
}

function dateLabel(date: string) {
  return new Date(`${date}T12:00:00`).toLocaleDateString(undefined, { month: "short", day: "numeric", year: "numeric" });
}

export default function ActivityPage() {
  const { session, ready } = useSession();
  const [days, setDays] = useState<90 | 365>(90);
  const [summary, setSummary] = useState<Summary>(emptySummary);
  const [selectedDate, setSelectedDate] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [activityType, setActivityType] = useState("practice");
  const [activityDate, setActivityDate] = useState(localToday);
  const [activityTitle, setActivityTitle] = useState("");
  const [duration, setDuration] = useState("");
  const [matchDate, setMatchDate] = useState(localToday);
  const [opponent, setOpponent] = useState("");
  const [competition, setCompetition] = useState("");
  const [matchFormat, setMatchFormat] = useState("T20");
  const [shareMatch, setShareMatch] = useState(false);
  const [overs, setOvers] = useState<DraftOver[]>([{ runs: 0, wickets: 0, boundaries: 0, legal_balls: 6 }]);
  const [selectedOvers, setSelectedOvers] = useState<Record<string, number>>({});

  const loadSummary = useCallback(async (range = days) => {
    setLoading(true);
    setError("");
    try {
      setSummary(await api<Summary>(`/api/v1/athlete-logs/summary?days=${range}`));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load your activity records.");
    } finally {
      setLoading(false);
    }
  }, [days]);

  useEffect(() => {
    if (ready && session?.role === "athlete") void loadSummary(days);
  }, [ready, session?.role, session?.token, days, loadSummary]);

  const eventsByDate = useMemo(() => {
    const groups = new Map<string, ActivityEvent[]>();
    for (const event of summary.events) groups.set(event.activity_date, [...(groups.get(event.activity_date) || []), event]);
    return groups;
  }, [summary.events]);

  const calendar = useMemo(() => {
    const end = new Date(`${localToday()}T12:00:00`);
    const dates = Array.from({ length: days }, (_, index) => {
      const date = new Date(end);
      date.setDate(end.getDate() - (days - index - 1));
      return date.toISOString().slice(0, 10);
    });
    const startWeekday = new Date(`${dates[0]}T12:00:00`).getDay();
    return [...Array(startWeekday).fill(null), ...dates];
  }, [days]);

  const selectedEvents = selectedDate ? eventsByDate.get(selectedDate) || [] : [];

  async function submitTraining(event: FormEvent) {
    event.preventDefault();
    setSaving(true);
    setError("");
    setNotice("");
    try {
      await api("/api/v1/athlete-logs/sessions", {
        method: "POST",
        body: JSON.stringify({
          activity_type: activityType,
          activity_date: activityDate,
          title: activityTitle.trim(),
          duration_minutes: duration ? Number(duration) : null,
        }),
      });
      setActivityTitle("");
      setDuration("");
      setNotice("Training session recorded.");
      await loadSummary();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save this session.");
    } finally {
      setSaving(false);
    }
  }

  async function submitMatch(event: FormEvent) {
    event.preventDefault();
    setSaving(true);
    setError("");
    setNotice("");
    try {
      await api("/api/v1/athlete-logs/matches", {
        method: "POST",
        body: JSON.stringify({
          played_on: matchDate,
          opponent: opponent.trim(),
          competition: competition.trim() || null,
          match_format: matchFormat,
          visible_to_scouts: shareMatch,
          innings: overs.map((over, index) => ({ over: index + 1, ...over })),
        }),
      });
      setOpponent("");
      setCompetition("");
      setOvers([{ runs: 0, wickets: 0, boundaries: 0, legal_balls: 6 }]);
      setShareMatch(false);
      setNotice("Match timeline recorded.");
      await loadSummary();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save this match.");
    } finally {
      setSaving(false);
    }
  }

  function updateOver(index: number, field: keyof DraftOver, value: string) {
    setOvers((previous) => previous.map((over, row) => row === index ? { ...over, [field]: Number(value) } : over));
  }

  async function shareSeasonRecap() {
    if (days !== 365) return;
    const text = [
      "My last 365 days in cricket, recorded on ORVYN:",
      `${summary.training_sessions} training sessions`,
      `${summary.matches} match records · ${summary.runs_recorded} runs in logged innings`,
      `${summary.video_reviews} completed video reviews`,
      `Most active recorded month: ${summary.active_month || "No activity logged yet"}`,
      "Counts reflect my own logged records, not a complete career history.",
    ].join("\n");
    try {
      if (navigator.share) {
        await navigator.share({ title: "My ORVYN season recap", text });
      } else {
        await navigator.clipboard.writeText(text);
        setNotice("Season recap copied. You can paste it into a message or post.");
      }
    } catch (err) {
      if (err instanceof DOMException && err.name === "AbortError") return;
      setError(err instanceof Error ? err.message : "Could not share the season recap.");
    }
  }

  if (!ready) return <p className="muted" role="status">Loading your activity…</p>;
  if (!session || session.role !== "athlete") {
    return (
      <div className="panel stack" style={{ maxWidth: 560, margin: "3rem auto" }}>
        <h2>Athlete activity</h2>
        <p className="muted">Sign in with an athlete account to record and review your private activity history.</p>
        <Link className="btn seam" href="/auth">Sign in</Link>
      </div>
    );
  }

  return (
    <>
      <PageHead
        title="Your cricket activity"
        intro="A record of training, matches and completed video reviews. Only you can see your personal training log."
        action={<Link className="btn small secondary" href="/dashboard/athlete">Athlete dashboard</Link>}
      />
      {error && <p className="caveat" role="alert">{error}</p>}
      {notice && <p className="tag" role="status">{notice}</p>}

      <section className="panel stack" aria-labelledby="consistency-heading">
        <div className="row between">
          <div>
            <h2 id="consistency-heading">Consistency, recorded</h2>
            <p className="muted small">No rankings. Counts come from the activity and match records you entered.</p>
          </div>
          <div className="row" role="group" aria-label="Activity period">
            {[90, 365].map((range) => (
              <button key={range} type="button" className={days === range ? "btn small" : "btn small secondary"} onClick={() => setDays(range as 90 | 365)} aria-pressed={days === range}>
                {range} days
              </button>
            ))}
          </div>
        </div>
        <div className="grid-4">
          <div><strong>{summary.activity_days}</strong><p className="muted small">active days</p></div>
          <div><strong>{summary.training_sessions}</strong><p className="muted small">training sessions</p></div>
          <div><strong>{summary.match_days}</strong><p className="muted small">match days</p></div>
          <div><strong>{summary.video_reviews}</strong><p className="muted small">completed video reviews</p></div>
        </div>
        {loading ? <p className="muted small" role="status">Updating activity…</p> : (
          <div className="activity-heatmap" role="group" aria-label={`${days}-day activity calendar`} style={{ display: "grid", gridAutoFlow: "column", gridTemplateRows: "repeat(7, 14px)", gridAutoColumns: "14px", gap: 3, overflowX: "auto", padding: ".35rem 0" }}>
            {calendar.map((date, index) => {
              const count = date ? eventsByDate.get(date)?.length || 0 : 0;
              const shade = count === 0 ? "var(--line)" : count === 1 ? "#b9d1c0" : count <= 3 ? "#78a88a" : "var(--outfield)";
              return date ? (
                <button key={date} type="button" onClick={() => setSelectedDate(date)} aria-label={`${dateLabel(date)}: ${count} recorded activities`} aria-pressed={selectedDate === date} title={`${dateLabel(date)} · ${count} activities`} style={{ width: 14, height: 14, padding: 0, border: selectedDate === date ? "2px solid var(--ink)" : "1px solid rgba(22,35,29,.12)", borderRadius: 2, background: shade, cursor: "pointer" }} />
              ) : <span key={`empty-${index}`} aria-hidden="true" style={{ width: 14, height: 14 }} />;
            })}
          </div>
        )}
        <div className="row between">
          <span className="muted small">{dateLabel(calendar.find((day): day is string => day !== null) || localToday())}</span>
          <span className="muted small">Less <span aria-hidden="true">□ ▧ ▨ ■</span> More activity</span>
        </div>
        {selectedDate && (
          <div className="panel" style={{ background: "var(--paper)" }}>
            <div className="row between"><h3>{dateLabel(selectedDate)}</h3><button className="btn small secondary" onClick={() => setSelectedDate(null)}>Close</button></div>
            {selectedEvents.length ? <ul className="stack" style={{ margin: ".75rem 0 0", paddingLeft: "1.25rem" }}>
              {selectedEvents.map((event) => <li key={`${event.activity_type}-${event.id}`}><strong>{event.title}</strong><span className="muted small"> · {event.activity_type.replace("_", " ")} · {event.detail}</span></li>)}
            </ul> : <p className="muted small" style={{ marginTop: ".5rem" }}>No records for this date.</p>}
          </div>
        )}
      </section>

      <section className="grid-2" style={{ alignItems: "start", marginTop: "1.25rem" }}>
        <form className="panel stack" onSubmit={submitTraining}>
          <h2>Log training</h2>
          <label className="field"><span>Session type</span><select value={activityType} onChange={(event) => setActivityType(event.target.value)}>
            <option value="practice">Practice</option><option value="strength">Strength</option><option value="conditioning">Conditioning</option><option value="recovery">Recovery</option>
          </select></label>
          <label className="field"><span>Session name</span><input required minLength={2} maxLength={120} value={activityTitle} onChange={(event) => setActivityTitle(event.target.value)} placeholder="e.g. Batting nets" /></label>
          <div className="grid-2">
            <label className="field"><span>Date</span><input required type="date" max={localToday()} value={activityDate} onChange={(event) => setActivityDate(event.target.value)} /></label>
            <label className="field"><span>Duration (minutes)</span><input type="number" min={1} max={1440} value={duration} onChange={(event) => setDuration(event.target.value)} /></label>
          </div>
          <button className="btn seam" disabled={saving}>{saving ? "Saving…" : "Record session"}</button>
        </form>

        <form className="panel stack" onSubmit={submitMatch}>
          <h2>Log a match innings</h2>
          <div className="grid-2">
            <label className="field"><span>Match date</span><input required type="date" max={localToday()} value={matchDate} onChange={(event) => setMatchDate(event.target.value)} /></label>
            <label className="field"><span>Format</span><select value={matchFormat} onChange={(event) => setMatchFormat(event.target.value)}><option>T20</option><option>ODI</option><option>Test</option><option>Multi-day</option></select></label>
          </div>
          <label className="field"><span>Opponent</span><input required minLength={2} maxLength={120} value={opponent} onChange={(event) => setOpponent(event.target.value)} /></label>
          <label className="field"><span>Competition (optional)</span><input maxLength={120} value={competition} onChange={(event) => setCompetition(event.target.value)} /></label>
          <div className="stack">
            <div className="row between"><h3>Innings by over</h3><button type="button" className="btn small secondary" onClick={() => setOvers((previous) => [...previous, { runs: 0, wickets: 0, boundaries: 0, legal_balls: 6 }])} disabled={overs.length >= 100}>Add over</button></div>
            {overs.map((over, index) => (
              <fieldset key={index} className="panel grid-4" style={{ padding: ".5rem", gap: ".4rem" }}>
                <legend className="small">Over {index + 1}</legend>
                {([
                  ["runs", "Runs", 36], ["wickets", "Wickets", 10], ["boundaries", "Boundaries", 12], ["legal_balls", "Legal balls", 6],
                ] as const).map(([field, label, max]) => (
                  <label className="field" key={field}><span className="small">{label}</span><input type="number" min={0} max={max} required value={over[field]} onChange={(event) => updateOver(index, field, event.target.value)} /></label>
                ))}
                {overs.length > 1 && <button type="button" className="btn small secondary" onClick={() => setOvers((previous) => previous.filter((_, row) => row !== index))}>Remove over</button>}
              </fieldset>
            ))}
          </div>
          <label className="row" style={{ flexWrap: "nowrap" }}>
            <input type="checkbox" checked={shareMatch} onChange={(event) => setShareMatch(event.target.checked)} style={{ width: 20, height: 20 }} />
            <span className="small">Share this match date with eligible evaluator accounts (innings details stay private)</span>
          </label>
          <button className="btn seam" disabled={saving}>{saving ? "Saving…" : "Record match"}</button>
        </form>
      </section>

      <section className="stack" style={{ marginTop: "1.5rem" }} aria-labelledby="match-timeline">
        <div className="row between"><div><h2 id="match-timeline">Match timelines</h2><p className="muted small">Over-by-over totals shown exactly as entered; no inferred phases or momentum labels.</p></div><Link className="btn small secondary" href="/studio">Compare video sessions</Link></div>
        {!summary.matches_data.length && <div className="panel"><p className="muted">Log an innings to build your first match timeline.</p></div>}
        {summary.matches_data.map((match) => {
          const maxRuns = Math.max(1, ...match.innings.map((over) => over.runs));
          const selectedOver = match.innings[(selectedOvers[match.id] || 1) - 1];
          return (
            <article key={match.id} className="panel stack">
              <div className="row between">
                <div><h3>{match.opponent}</h3><p className="muted small">{dateLabel(match.played_on)} · {match.match_format}{match.competition ? ` · ${match.competition}` : ""}</p></div>
                <strong>{match.runs}/{match.wickets} <span className="muted small">· {match.boundaries} boundaries · {match.legal_balls} legal balls</span></strong>
              </div>
              <div className="match-over-timeline" style={{ display: "grid", gridTemplateColumns: `repeat(${match.innings.length}, minmax(26px, 1fr))`, alignItems: "end", gap: 4, minHeight: 128, overflowX: "auto", borderBottom: "1px solid var(--line)", padding: ".5rem 0" }}>
                {match.innings.map((over) => (
                  <div key={over.over} role="button" tabIndex={0} aria-pressed={(selectedOvers[match.id] || 1) === over.over} aria-label={`Select over ${over.over}: ${over.runs} runs, ${over.wickets} wickets, ${over.boundaries} boundaries`} onClick={() => setSelectedOvers((previous) => ({ ...previous, [match.id]: over.over }))} onKeyDown={(event) => { if (event.key === "Enter" || event.key === " ") setSelectedOvers((previous) => ({ ...previous, [match.id]: over.over })); }} title={`Over ${over.over}: ${over.runs} runs, ${over.wickets} wickets, ${over.boundaries} boundaries`} style={{ display: "grid", gridTemplateRows: "1fr auto auto auto", justifyItems: "center", height: 112, gap: 3, cursor: "pointer", outline: (selectedOvers[match.id] || 1) === over.over ? "2px solid var(--outfield)" : "none" }}>
                    <div style={{ alignSelf: "end", height: `${Math.max(4, (over.runs / maxRuns) * 70)}px`, width: "100%", background: over.wickets ? "var(--stump)" : "var(--outfield)", borderRadius: "3px 3px 0 0" }} />
                    <strong className="small">{over.runs}{over.wickets ? `/${over.wickets}` : ""}</strong>
                    <span className="muted" style={{ fontSize: ".65rem" }}>{over.boundaries ? `● ${over.boundaries}` : ""}</span>
                    <span className="muted" style={{ fontSize: ".65rem" }}>Ov {over.over}</span>
                  </div>
                ))}
              </div>
              {selectedOver && <p className="small" role="status">Over {selectedOver.over}: {selectedOver.runs} runs · {selectedOver.wickets} wickets · {selectedOver.boundaries} boundaries · {selectedOver.legal_balls} legal balls (entered totals).</p>}
              <p className="muted small">A bar height represents runs in that over relative to this innings. Wicket bars are marked in gold. Source: your entered over totals.</p>
            </article>
          );
        })}
      </section>

      <section className="panel stack" style={{ marginTop: "1.5rem" }} aria-labelledby="season-summary">
        <div className="row between">
          <h2 id="season-summary">Your season, in evidence</h2>
          <button type="button" className="btn small secondary" onClick={() => void shareSeasonRecap()} disabled={days !== 365 || loading}>
            Share season recap
          </button>
        </div>
        <p className="muted small">Last 365 days · this recap includes logged sessions, entered innings and completed video analyses only.</p>
        {summary.days === 365 ? (
          <>
            <div className="grid-4">
              <div><strong>{summary.training_sessions}</strong><p className="muted small">training sessions</p></div>
              <div><strong>{summary.matches}</strong><p className="muted small">match records</p></div>
              <div><strong>{summary.runs_recorded}</strong><p className="muted small">runs in logged innings</p></div>
              <div><strong>{summary.video_reviews}</strong><p className="muted small">completed video reviews</p></div>
            </div>
            <p className="small">Most active recorded month: <strong>{summary.active_month || "No activity logged yet"}</strong></p>
            {summary.movement_comparisons.length > 0 && (
              <div className="honest">
                <strong>Comparable measured changes</strong>
                <ul className="stack" style={{ margin: ".5rem 0 0", paddingLeft: "1.25rem" }}>
                  {summary.movement_comparisons.map((item) => (
                    <li key={item.metric_name} className="small">
                      {item.metric_name.replaceAll("_", " ")}: {item.earlier_mean.toFixed(2)} → {item.latest_mean.toFixed(2)} {item.unit} ({item.change > 0 ? "+" : ""}{item.change.toFixed(2)}); {item.earlier_samples}/{item.latest_samples} samples, reports {item.earlier_date} and {item.latest_date}.
                    </li>
                  ))}
                </ul>
                <p className="muted small">Same camera angle, available metric samples only. This is a 2D measurement difference, not a coaching assessment.</p>
              </div>
            )}
          </>
        ) : <p className="muted">Switch the activity calendar to 365 days to view your annual recap.</p>}
      </section>
    </>
  );
}
