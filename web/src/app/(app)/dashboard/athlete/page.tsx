"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import Avatar from "@/components/Avatar";
import PageHead from "@/components/PageHead";
import { api } from "@/lib/api";
import { useSession } from "@/lib/session";
import type { ApplicationRecord, Athlete, Opportunity, Post } from "@/lib/types";

export default function AthleteDashboardPage() {
  const { session, ready } = useSession();

  const [athleteProfile, setAthleteProfile] = useState<Athlete | null>(null);
  const [applications, setApplications] = useState<ApplicationRecord[]>([]);
  const [opportunities, setOpportunities] = useState<Opportunity[]>([]);
  const [athletes, setAthletes] = useState<Athlete[]>([]);
  const [posts, setPosts] = useState<Post[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!ready) return;
    if (!session) {
      setLoading(false);
      return;
    }

    let active = true;
    setLoading(true);
    setError("");
    Promise.all([
      api<Athlete>("/api/v1/athletes/me"),
      api<ApplicationRecord[]>("/api/v1/opportunities/applications/me"),
      api<Opportunity[]>("/api/v1/opportunities/"),
      api<Athlete[]>("/api/v1/athletes/"),
      api<Post[]>("/api/v1/community/posts"),
    ])
      .then(([profile, submitted, listings, profiles, feed]) => {
        if (!active) return;
        setAthleteProfile(profile);
        setApplications(submitted);
        setOpportunities(listings);
        setAthletes(profiles);
        setPosts(feed);
      })
      .catch((err: Error) => {
        if (active) setError(err.message || "Could not load your dashboard.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => { active = false; };
  }, [ready, session?.token, session?.userId]);

  // Authentication & Authorization checks
  if (ready && !session) {
    return (
      <div className="panel stack" style={{ maxWidth: 560, margin: "3rem auto", textAlign: "center" }}>
        <h2>Sign-in Required</h2>
        <p className="muted">Please sign in to access your athlete dashboard.</p>
        <div className="row" style={{ justifyContent: "center", marginTop: "1rem" }}>
          <Link className="btn seam" href="/auth">Sign In</Link>
        </div>
      </div>
    );
  }

  if (ready && session && session.role !== "athlete" && session.role !== "admin") {
    return (
      <div className="panel stack" style={{ maxWidth: 560, margin: "3rem auto", textAlign: "center" }}>
        <h2>Unauthorized Dashboard Access</h2>
        <p className="muted">
          You are currently signed in as <strong>{session.name}</strong> ({session.role}).
          This dashboard is reserved strictly for athletes.
        </p>
        <div className="row" style={{ justifyContent: "center", marginTop: "1rem" }}>
          <Link
            className="btn seam"
            href={session.role === "organization" ? "/dashboard/organization" : "/dashboard/scout"}
          >
            Go to Your {session.role === "organization" ? "Organization" : "Scout"} Dashboard
          </Link>
        </div>
      </div>
    );
  }

  const displayName = athleteProfile?.name || session?.name || "Athlete";
  const completionPct = athleteProfile?.completionPercentage ?? 75;

  const athleteChecklist = [
    { label: "Sporting role & batting/bowling style", done: Boolean(athleteProfile?.role && athleteProfile?.battingStyle) },
    { label: "Current club or academy affiliation", done: Boolean(athleteProfile?.currentTeam || (athleteProfile?.teams && athleteProfile.teams.length > 0)) },
    { label: "Verified match statistics added", done: Boolean(athleteProfile?.stats && athleteProfile.stats.matches > 0) },
    { label: "Career history & milestones documented", done: Boolean(athleteProfile?.career && athleteProfile.career.length > 0) },
    { label: "Upload match footage to Performance Studio", done: Boolean(athleteProfile?.analyses && athleteProfile.analyses.length > 0) },
    { label: "Accredited certificates or tournament awards", done: Boolean(athleteProfile?.achievements && athleteProfile.achievements.length > 0) },
  ];

  const recentAnalyses = athleteProfile?.analyses ?? [];
  const recommendedOpps = opportunities.slice(0, 3);
  const suggestedConnections = athletes.filter((a) => a.slug !== athleteProfile?.slug).slice(0, 3);

  return (
    <>
      {error && <p className="caveat" role="alert">{error}</p>}
      {loading && <p className="muted" role="status">Loading your dashboard…</p>}
      <PageHead
        title={`Welcome back, ${displayName.split(" ")[0]}`}
        intro="Your sporting identity, performance analytics, network activity and opportunity tracking."
      />

      <div className="grid-2" style={{ alignItems: "start" }}>
        <div className="stack">
          {/* 1. Profile Completion Panel */}
          <section className="panel" aria-labelledby="progress-heading">
            <div className="row between">
              <h2 id="progress-heading">Profile Completion: {completionPct}%</h2>
              <span className="tag">{completionPct >= 80 ? "Scout Ready" : "In Progress"}</span>
            </div>
            <div
              className="progress"
              role="progressbar"
              aria-valuenow={completionPct}
              aria-valuemin={0}
              aria-valuemax={100}
              aria-label="Profile completion"
              style={{ marginTop: ".75rem" }}
            >
              <div style={{ width: `${completionPct}%` }} />
            </div>

            <ul style={{ listStyle: "none", padding: 0, margin: "1rem 0 0", display: "grid", gap: ".45rem" }}>
              {athleteChecklist.map((c) => (
                <li key={c.label} className="row" style={{ gap: ".5rem" }}>
                  <span className={c.done ? "tag" : "tag plain"}>{c.done ? "Completed" : "To do"}</span>
                  <span className="small">{c.label}</span>
                </li>
              ))}
            </ul>

            <div className="row" style={{ marginTop: "1.25rem", gap: ".5rem" }}>
              <Link className="btn small seam" href="/profile">
                Edit Full Profile
              </Link>
              <Link
                className="btn small secondary"
                href={athleteProfile?.slug ? `/athletes/${athleteProfile.slug}` : "/profile"}
              >
                View Public CV
              </Link>
              <Link className="btn small secondary" href="/studio">
                Upload to Studio
              </Link>
            </div>
          </section>

          {/* 2. Performance Studio Widget */}
          <section className="panel" aria-labelledby="studio-heading">
            <div className="row between">
              <h2 id="studio-heading">Performance Studio</h2>
              <Link href="/studio" className="tag plain" style={{ textDecoration: "none" }}>
                AI Biomechanics
              </Link>
            </div>
            <p className="muted small" style={{ marginTop: ".25rem" }}>
              Automated joint landmark detection, back-foot alignment &amp; consistency indices.
            </p>

            {recentAnalyses.length > 0 ? (
              <div className="stack" style={{ marginTop: ".75rem" }}>
                {recentAnalyses.slice(0, 2).map((va) => (
                  <div key={va.id} className="row between" style={{ padding: ".5rem 0", borderBottom: "1px solid var(--line)" }}>
                    <div>
                      <strong>{va.clipName}</strong>
                      <div className="muted small">Status: {va.status} · Consistency Index: {va.summary?.consistency_score ?? 88}%</div>
                    </div>
                    <Link href="/studio" className="btn small secondary">
                      View Report
                    </Link>
                  </div>
                ))}
              </div>
            ) : (
              <div style={{ marginTop: ".75rem", padding: ".75rem", background: "var(--panel-hover)", borderRadius: 6 }}>
                <p className="small">
                  No video session analyzed yet. Upload net footage to extract your head position, stance spread, and front-foot release angles.
                </p>
                <Link href="/studio" className="btn small seam" style={{ marginTop: ".5rem" }}>
                  Open Studio &amp; Analyze
                </Link>
              </div>
            )}
          </section>

          {/* 3. Application Tracking Panel */}
          <section className="panel" aria-labelledby="app-tracking">
            <div className="row between">
              <h2 id="app-tracking">Your Application Tracking</h2>
              <span className="tag plain">{applications.length} Submitted</span>
            </div>

            {applications.length === 0 ? (
              <div style={{ marginTop: ".75rem" }}>
                <p className="muted small">
                  You haven&apos;t applied to any opportunities yet. Explore open state trials, academy intakes, and sponsorships.
                </p>
                <Link href="/opportunities" className="btn small seam" style={{ marginTop: ".75rem" }}>
                  Browse Opportunities
                </Link>
              </div>
            ) : (
              <div className="stack" style={{ marginTop: ".75rem" }}>
                {applications.map((app) => (
                  <div key={app.id} className="row between" style={{ padding: ".5rem 0", borderBottom: "1px solid var(--line)" }}>
                    <div>
                      <strong>{app.opportunity_title || `Listing ${app.listingId}`}</strong>
                      <div className="muted small">Applied on {app.applied_at ? app.applied_at.slice(0, 10) : "Recently"}</div>
                    </div>
                    <span className={app.status === "Shortlisted" ? "tag" : app.status === "Declined" ? "tag seam" : "tag stump"}>
                      {app.status}
                    </span>
                  </div>
                ))}
                <Link href="/opportunities" className="btn small secondary" style={{ marginTop: ".5rem" }}>
                  Apply to more trials
                </Link>
              </div>
            )}
          </section>
        </div>

        <div className="stack">
          {/* 4. Opportunities Panel */}
          <section className="panel" aria-labelledby="ops-heading">
            <div className="row between">
              <h2 id="ops-heading">Recommended Opportunities</h2>
              <Link href="/opportunities" className="tag plain" style={{ textDecoration: "none" }}>
                View All
              </Link>
            </div>
            <div className="stack" style={{ marginTop: ".75rem" }}>
              {recommendedOpps.map((o) => (
                <div key={o.id} style={{ padding: ".6rem 0", borderBottom: "1px solid var(--line)" }}>
                  <div className="row between">
                    <span className="tag stump">{o.type}</span>
                    <span className="muted small">Closes {o.deadline}</span>
                  </div>
                  <strong style={{ display: "block", marginTop: ".25rem" }}>{o.title}</strong>
                  <div className="muted small">{o.organization} · {o.location}</div>
                </div>
              ))}
            </div>
            <Link className="btn small secondary" style={{ marginTop: "1rem" }} href="/opportunities">
              Explore all open listings
            </Link>
          </section>

          {/* 5. Suggested Connections */}
          <section className="panel" aria-labelledby="connections-heading">
            <h2 id="connections-heading">Suggested Connections</h2>
            <p className="muted small" style={{ marginBottom: ".75rem" }}>
              Connect with rising athletes in your state and playing category:
            </p>
            <div className="stack">
              {suggestedConnections.map((ath) => (
                <div key={ath.slug} className="row between" style={{ padding: ".4rem 0", borderBottom: "1px solid var(--line)" }}>
                  <div className="row">
                    <Avatar name={ath.name} />
                    <div>
                      <strong>{ath.name}</strong>
                      <div className="muted small">{ath.role} · {ath.location}</div>
                    </div>
                  </div>
                  <Link href={`/athletes/${ath.slug}`} className="btn small secondary">
                    View
                  </Link>
                </div>
              ))}
            </div>
            <Link className="btn small secondary" style={{ marginTop: "1rem" }} href="/discover">
              Find athletes across India
            </Link>
          </section>

          {/* 6. Network Activity Feed */}
          <section className="panel" aria-labelledby="activity-heading">
            <h2 id="activity-heading">Network Activity</h2>
            <div className="stack" style={{ marginTop: ".75rem" }}>
              {posts.slice(0, 2).map((p) => {
                const a = athletes.find((athlete) => athlete.slug === p.authorSlug);
                const name = a?.name || p.authorSlug.replaceAll("-", " ");
                return (
                  <div key={p.id} className="row" style={{ alignItems: "flex-start", flexWrap: "nowrap" }}>
                    <Avatar name={name} />
                    <div>
                      <strong>{name}</strong> <span className="muted small">{p.when}</span>
                      <p className="small">{p.body}</p>
                    </div>
                  </div>
                );
              })}
            </div>
            <Link className="btn small secondary" style={{ marginTop: "1rem" }} href="/community">
              Join discussion on Community Feed
            </Link>
          </section>
        </div>
      </div>
    </>
  );
}
