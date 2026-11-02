"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import PageHead from "@/components/PageHead";
import Avatar from "@/components/Avatar";
import { athleteBySlug, athletes, currentAthlete, opportunities, posts } from "@/lib/mock";
import { useSession } from "@/lib/session";
import type { Athlete, Opportunity } from "@/lib/types";

const athleteChecklist = [
  { label: "Personal and sporting information", done: true },
  { label: "Role, batting and bowling style", done: true },
  { label: "Team and career history", done: true },
  { label: "Verified tournament achievement", done: true },
  { label: "Upload video to Performance Studio", done: false },
  { label: "Add certificate or accreditation", done: false },
];

export default function Dashboard() {
  const { session, ready } = useSession();
  const [shortlistedSlugs, setShortlistedSlugs] = useState<string[]>([]);
  const [liveOpps, setLiveOpps] = useState<Opportunity[]>(opportunities);
  const [liveAthletes, setLiveAthletes] = useState<Athlete[]>(athletes);

  useEffect(() => {
    try {
      const stored = localStorage.getItem("orvyn.shortlist");
      if (stored) setShortlistedSlugs(JSON.parse(stored));
    } catch {}

    const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    fetch(`${base}/api/v1/opportunities`)
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data && Array.isArray(data) && data.length > 0) setLiveOpps(data);
      })
      .catch(() => {});

    fetch(`${base}/api/v1/athletes`)
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data && Array.isArray(data) && data.length > 0) setLiveAthletes(data);
      })
      .catch(() => {});
  }, []);

  const role = session?.role ?? "athlete";
  const displayName = session?.name || (role === "athlete" ? currentAthlete.name : "Member");

  // Athlete Dashboard Calculation
  const doneCount = athleteChecklist.filter((c) => c.done).length;
  const pct = Math.round((doneCount / athleteChecklist.length) * 100);
  const nextOps = liveOpps
    .filter((o) => o.reviewed && o.ageCategories.includes(currentAthlete.ageCategory))
    .sort((a, b) => a.deadline.localeCompare(b.deadline))
    .slice(0, 3);

  // Scout / Coach View
  if (role === "scout" || role === "coach") {
    const shortlistedAthletes = liveAthletes.filter((a) => shortlistedSlugs.includes(a.slug));
    const recentTalent = liveAthletes.slice(0, 4);

    return (
      <>
        <PageHead
          title={`Welcome back, ${displayName}`}
          intro={`Scouting radar & talent discovery dashboard. Tracking emerging cricketers across age categories.`}
        />

        <div className="grid-2" style={{ alignItems: "start" }}>
          <div className="stack">
            {/* Shortlist Card */}
            <section className="panel" aria-labelledby="shortlist-heading">
              <div className="row between">
                <h2 id="shortlist-heading">Your Shortlisted Athletes</h2>
                <span className="tag">{shortlistedAthletes.length} Saved</span>
              </div>
              {shortlistedAthletes.length === 0 ? (
                <div style={{ marginTop: ".75rem" }}>
                  <p className="muted small">
                    You haven&apos;t shortlisted any athletes yet. Use the discovery directory to find players and click &quot;Shortlist&quot;.
                  </p>
                  <Link className="btn small seam" style={{ marginTop: "1rem" }} href="/discover">
                    Explore Athlete Directory
                  </Link>
                </div>
              ) : (
                <div className="stack" style={{ marginTop: ".75rem" }}>
                  {shortlistedAthletes.map((a) => (
                    <div key={a.slug} className="row between" style={{ padding: ".5rem 0", borderBottom: "1px solid var(--line)" }}>
                      <div className="row">
                        <Avatar name={a.name} />
                        <div>
                          <strong>{a.name}</strong>
                          <div className="muted small">{a.role} · {a.location} · {a.ageCategory}</div>
                        </div>
                      </div>
                      <Link href={`/athletes/${a.slug}`} className="btn small secondary">
                        View CV
                      </Link>
                    </div>
                  ))}
                  <Link href="/discover" className="btn small secondary" style={{ marginTop: ".5rem" }}>
                    Find more athletes
                  </Link>
                </div>
              )}
            </section>

            {/* Quick Filter Shortcuts */}
            <section className="panel" aria-labelledby="quick-filters">
              <h2 id="quick-filters">Scout Filter Shortcuts</h2>
              <p className="muted small" style={{ marginBottom: "1rem" }}>
                Jump directly to focused talent pipelines:
              </p>
              <div className="chips">
                <Link href="/discover?role=Top-order+batter" className="chip">Top-order Batters</Link>
                <Link href="/discover?role=Fast+bowler" className="chip">Fast Bowlers</Link>
                <Link href="/discover?role=All-rounder" className="chip">All-rounders</Link>
                <Link href="/discover?age=Under+19" className="chip">Under 19 Cohort</Link>
                <Link href="/discover?level=State" className="chip">State Level</Link>
              </div>
            </section>
          </div>

          <div className="stack">
            {/* Recent Talent Feed */}
            <section className="panel" aria-labelledby="talent-radar">
              <div className="row between">
                <h2 id="talent-radar">Recent Talent Inflow</h2>
                <span className="tag plain">Live</span>
              </div>
              <div className="stack" style={{ marginTop: ".75rem" }}>
                {recentTalent.map((a) => (
                  <div key={a.slug} className="row between" style={{ padding: ".5rem 0", borderBottom: "1px solid var(--line)" }}>
                    <div className="row">
                      <Avatar name={a.name} />
                      <div>
                        <strong>{a.name}</strong>
                        <div className="muted small">{a.role} · {a.level}</div>
                        <div className="muted small">
                          {a.stats.runs > 0 ? `${a.stats.runs} runs (Avg ${a.stats.battingAvg})` : `${a.stats.wickets} wickets (Econ ${a.stats.economy})`}
                        </div>
                      </div>
                    </div>
                    <Link href={`/athletes/${a.slug}`} className="btn small secondary">
                      Profile
                    </Link>
                  </div>
                ))}
              </div>
              <div className="row" style={{ marginTop: "1rem" }}>
                <Link className="btn small" href="/discover">View all {liveAthletes.length} athletes</Link>
                <Link className="btn small secondary" href="/studio">Performance Studio</Link>
              </div>
            </section>

            {/* Network Discussion */}
            <section className="panel" aria-labelledby="network-scout">
              <h2 id="network-scout">Recent Match Updates</h2>
              <div className="stack" style={{ marginTop: ".75rem" }}>
                {posts.slice(0, 2).map((p) => {
                  const a = athleteBySlug(p.authorSlug)!;
                  return (
                    <div key={p.id} className="row" style={{ alignItems: "flex-start", flexWrap: "nowrap" }}>
                      <Avatar name={a.name} />
                      <div>
                        <strong>{a.name}</strong> <span className="muted small">{p.when}</span>
                        <p className="small">{p.body}</p>
                      </div>
                    </div>
                  );
                })}
              </div>
              <Link className="btn small secondary" style={{ marginTop: "1rem" }} href="/community">
                Open Community Feed
              </Link>
            </section>
          </div>
        </div>
      </>
    );
  }

  // Organization View
  if (role === "organization") {
    return (
      <>
        <PageHead
          title={`Organization Hub: ${displayName}`}
          intro="Manage trials, publish admissions, and review prospective athlete applicants."
        />

        <div className="grid-2" style={{ alignItems: "start" }}>
          <div className="stack">
            <section className="panel" aria-labelledby="org-actions">
              <h2 id="org-actions">Organization Overview</h2>
              <div className="stat-row" style={{ marginTop: ".75rem" }}>
                <div className="stat">
                  <b>{liveOpps.length}</b>
                  <span>Published Opportunities</span>
                </div>
                <div className="stat">
                  <b>4</b>
                  <span>Active Applicants</span>
                </div>
                <div className="stat">
                  <b>1</b>
                  <span>Under Review</span>
                </div>
              </div>
              <div className="row" style={{ marginTop: "1.25rem" }}>
                <Link className="btn small seam" href="/organization">
                  Publish New Listing
                </Link>
                <Link className="btn small secondary" href="/organization">
                  Manage Applications
                </Link>
              </div>
            </section>

            <section className="panel" aria-labelledby="org-listings">
              <h2 id="org-listings">Your Opportunities &amp; Trials</h2>
              <div className="stack" style={{ marginTop: ".75rem" }}>
                {liveOpps.slice(0, 3).map((o) => (
                  <div key={o.id} style={{ padding: ".6rem 0", borderBottom: "1px solid var(--line)" }}>
                    <div className="row between">
                      <span className="tag stump">{o.type}</span>
                      <span className="muted small">Deadline {o.deadline}</span>
                    </div>
                    <strong style={{ display: "block", marginTop: ".25rem" }}>{o.title}</strong>
                    <div className="muted small">{o.organization} · {o.location}</div>
                  </div>
                ))}
              </div>
              <Link className="btn small secondary" style={{ marginTop: "1rem" }} href="/organization">
                View all listings &amp; candidates
              </Link>
            </section>
          </div>

          <div className="stack">
            <section className="panel" aria-labelledby="talent-scout">
              <h2 id="talent-scout">Recruit by Playing Level</h2>
              <p className="muted small" style={{ marginBottom: "1rem" }}>
                Search cricketers matching your academy or club criteria:
              </p>
              <div className="chips">
                <Link href="/discover?level=Academy" className="chip">Academy Prospects</Link>
                <Link href="/discover?level=Club" className="chip">Club Players</Link>
                <Link href="/discover?level=District" className="chip">District Selects</Link>
                <Link href="/discover?level=State" className="chip">State Representatives</Link>
              </div>
              <div style={{ marginTop: "1.25rem" }}>
                <Link className="btn small" href="/discover">
                  Open Discovery Tool
                </Link>
              </div>
            </section>

            <section className="panel" aria-labelledby="org-network">
              <h2 id="org-network">Community Updates</h2>
              <div className="stack" style={{ marginTop: ".75rem" }}>
                {posts.slice(0, 2).map((p) => {
                  const a = athleteBySlug(p.authorSlug)!;
                  return (
                    <div key={p.id} className="row" style={{ alignItems: "flex-start", flexWrap: "nowrap" }}>
                      <Avatar name={a.name} />
                      <div>
                        <strong>{a.name}</strong> <span className="muted small">{p.when}</span>
                        <p className="small">{p.body}</p>
                      </div>
                    </div>
                  );
                })}
              </div>
              <Link className="btn small secondary" style={{ marginTop: "1rem" }} href="/community">
                Go to Community Feed
              </Link>
            </section>
          </div>
        </div>
      </>
    );
  }

  // Default: Athlete Dashboard
  return (
    <>
      <PageHead
        title={`Welcome back, ${displayName.split(" ")[0]}`}
        intro="Your sporting identity, performance studio, and career opportunities."
      />
      <div className="grid-2" style={{ alignItems: "start" }}>
        <div className="stack">
          <section className="panel" aria-labelledby="progress">
            <h2 id="progress">Profile progress: {pct}%</h2>
            <div className="progress" role="progressbar" aria-valuenow={pct} aria-valuemin={0} aria-valuemax={100} aria-label="Profile completion">
              <div style={{ width: `${pct}%` }} />
            </div>
            <ul style={{ listStyle: "none", padding: 0, margin: "1rem 0 0", display: "grid", gap: ".4rem" }}>
              {athleteChecklist.map((c) => (
                <li key={c.label} className="row" style={{ gap: ".5rem" }}>
                  <span className={c.done ? "tag" : "tag plain"}>{c.done ? "Done" : "To do"}</span>
                  {c.label}
                </li>
              ))}
            </ul>
            <div className="row" style={{ marginTop: "1rem" }}>
              <Link className="btn small seam" href="/studio">Upload footage</Link>
              <Link className="btn small secondary" href="/profile">Edit profile</Link>
              <Link className="btn small secondary" href={`/athletes/${currentAthlete.slug}`}>View public CV</Link>
            </div>
          </section>

          <section className="panel" aria-labelledby="ops">
            <h2 id="ops">Opportunities for {currentAthlete.ageCategory}</h2>
            <div className="stack">
              {nextOps.map((o) => (
                <div key={o.id}>
                  <div className="row">
                    <span className="tag stump">{o.type}</span>
                    <span className="muted small">Closes {o.deadline}</span>
                  </div>
                  <strong>{o.title}</strong>
                  <div className="muted small">{o.organization}</div>
                </div>
              ))}
            </div>
            <Link className="btn small secondary" style={{ marginTop: "1rem" }} href="/opportunities">
              See all opportunities
            </Link>
          </section>
        </div>

        <section className="panel" aria-labelledby="activity">
          <h2 id="activity">Network activity</h2>
          <div className="stack">
            {posts.slice(0, 3).map((p) => {
              const a = athleteBySlug(p.authorSlug)!;
              return (
                <div key={p.id} className="row" style={{ alignItems: "flex-start", flexWrap: "nowrap" }}>
                  <Avatar name={a.name} />
                  <div>
                    <strong>{a.name}</strong> <span className="muted small">{p.when}</span>
                    <p>{p.body}</p>
                  </div>
                </div>
              );
            })}
          </div>
          <Link className="btn small secondary" style={{ marginTop: "1rem" }} href="/community">
            Open community
          </Link>
        </section>
      </div>
    </>
  );
}
