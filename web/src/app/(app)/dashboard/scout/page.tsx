"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import Avatar from "@/components/Avatar";
import PageHead from "@/components/PageHead";
import { athletes, posts } from "@/lib/mock";
import { useSession } from "@/lib/session";
import type { ContactRequest, ScoutProfile, ScoutShortlistItem } from "@/lib/types";

export default function ScoutDashboardPage() {
  const { session, ready } = useSession();

  const [scoutProfile, setScoutProfile] = useState<ScoutProfile | null>(null);
  const [shortlist, setShortlist] = useState<ScoutShortlistItem[]>([]);
  const [contactRequests, setContactRequests] = useState<ContactRequest[]>([]);
  const [recentlyViewed, setRecentlyViewed] = useState<string[]>([]);
  const [notice, setNotice] = useState("");

  // Contact modal state
  const [targetAthleteSlug, setTargetAthleteSlug] = useState<string | null>(null);
  const [contactSubject, setContactSubject] = useState("");
  const [contactMessage, setContactMessage] = useState("");
  const [contactSending, setContactSending] = useState(false);
  const [contactError, setContactError] = useState("");

  useEffect(() => {
    if (!ready) return;

    const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    const token = session?.token || (typeof window !== "undefined" ? localStorage.getItem("orvyn.token") : "");
    const headers: Record<string, string> = token ? { Authorization: `Bearer ${token}` } : {};

    // 1. Fetch scout profile
    fetch(`${base}/api/v1/scouts/me`, { headers })
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data) setScoutProfile(data);
      })
      .catch(() => {});

    // 2. Fetch shortlist from backend
    fetch(`${base}/api/v1/scouts/shortlist`, { headers })
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data && Array.isArray(data)) setShortlist(data);
      })
      .catch(() => {});

    // 3. Fetch contact requests from backend
    fetch(`${base}/api/v1/scouts/contact-requests`, { headers })
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data && Array.isArray(data)) setContactRequests(data);
      })
      .catch(() => {});

    // 4. Load recently viewed from storage
    try {
      const stored = localStorage.getItem("orvyn.recently_viewed");
      if (stored) {
        setRecentlyViewed(JSON.parse(stored));
      } else {
        // default to top candidates
        setRecentlyViewed(["aarav-sen", "meera-iyer", "rohan-gill"]);
      }
    } catch {
      setRecentlyViewed(["aarav-sen", "meera-iyer", "rohan-gill"]);
    }
  }, [ready, session?.token]);

  // Authentication & Authorization checks
  if (ready && !session) {
    return (
      <div className="panel stack" style={{ maxWidth: 560, margin: "3rem auto", textAlign: "center" }}>
        <h2>Sign-in Required</h2>
        <p className="muted">Please sign in to access your scout dashboard.</p>
        <div className="row" style={{ justifyContent: "center", marginTop: "1rem" }}>
          <Link className="btn seam" href="/auth">Sign In</Link>
        </div>
      </div>
    );
  }

  if (ready && session && session.role !== "scout" && session.role !== "coach" && session.role !== "admin") {
    return (
      <div className="panel stack" style={{ maxWidth: 560, margin: "3rem auto", textAlign: "center" }}>
        <h2>Unauthorized Dashboard Access</h2>
        <p className="muted">
          You are currently signed in as <strong>{session.name}</strong> ({session.role}).
          This dashboard is reserved strictly for scouts and coaches.
        </p>
        <div className="row" style={{ justifyContent: "center", marginTop: "1rem" }}>
          <Link
            className="btn seam"
            href={session.role === "organization" ? "/dashboard/organization" : "/dashboard/athlete"}
          >
            Go to Your {session.role === "organization" ? "Organization" : "Athlete"} Dashboard
          </Link>
        </div>
      </div>
    );
  }

  const displayName = scoutProfile?.name || session?.name || "Scout";
  const orgName = scoutProfile?.organization || "Talent Radar";

  async function handleRemoveShortlist(slug: string) {
    const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    const token = session?.token || (typeof window !== "undefined" ? localStorage.getItem("orvyn.token") : "");
    const headers: Record<string, string> = token ? { Authorization: `Bearer ${token}` } : {};

    setShortlist((prev) => prev.filter((item) => item.athlete_slug !== slug));

    try {
      await fetch(`${base}/api/v1/scouts/shortlist/${slug}`, {
        method: "DELETE",
        headers,
      });
      setNotice(`Removed ${slug} from your shortlist.`);
      setTimeout(() => setNotice(""), 3000);
    } catch {}
  }

  async function handleSendContactRequest(e: React.FormEvent) {
    e.preventDefault();
    if (!targetAthleteSlug || !contactSubject.trim() || !contactMessage.trim()) {
      return setContactError("Please fill out both the subject and message.");
    }
    setContactError("");
    setContactSending(true);

    try {
      const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
      const token = session?.token || (typeof window !== "undefined" ? localStorage.getItem("orvyn.token") : "");
      const headers = {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      };

      const res = await fetch(`${base}/api/v1/scouts/contact-requests`, {
        method: "POST",
        headers,
        body: JSON.stringify({
          athlete_slug: targetAthleteSlug,
          subject: contactSubject.trim(),
          message: contactMessage.trim(),
        }),
      });

      if (res.ok) {
        const newReq = await res.json();
        setContactRequests([newReq, ...contactRequests]);
        setTargetAthleteSlug(null);
        setContactSubject("");
        setContactMessage("");
        setNotice(`Outreach request dispatched to ${targetAthleteSlug}.`);
        setTimeout(() => setNotice(""), 4000);
      } else {
        const errJson = await res.json().catch(() => null);
        setContactError(errJson?.detail || "Could not send outreach request.");
      }
    } catch (err: any) {
      setContactError(err?.message || "Error submitting contact request.");
    } finally {
      setContactSending(false);
    }
  }

  const recentlyViewedAthletes = athletes.filter((a) => recentlyViewed.includes(a.slug));

  return (
    <>
      <PageHead
        title={`Scout Radar: ${displayName}`}
        intro={`Scouting radar & talent discovery dashboard for ${orgName}. Tracking genuine cricket talent across age categories.`}
      />

      {notice && (
        <div style={{ padding: ".75rem 1rem", background: "var(--panel)", border: "1px solid var(--line)", borderRadius: 6, marginBottom: "1rem" }}>
          <p className="small" style={{ color: "var(--stump-lit)", fontWeight: 600 }}>{notice}</p>
        </div>
      )}

      <div className="grid-2" style={{ alignItems: "start" }}>
        <div className="stack">
          {/* 1. Saved Shortlists Panel */}
          <section className="panel" aria-labelledby="shortlist-head">
            <div className="row between">
              <h2 id="shortlist-head">Your Shortlisted Athletes</h2>
              <span className="tag">{shortlist.length} Saved in DB</span>
            </div>
            <p className="muted small" style={{ marginTop: ".25rem" }}>
              Players saved to your scouting roster with personal notes and radar tracking.
            </p>

            {shortlist.length === 0 ? (
              <div style={{ marginTop: ".75rem" }}>
                <p className="muted small">
                  Your shortlist is currently empty. Use the discovery tool to review batting and bowling metrics and click &quot;Shortlist&quot;.
                </p>
                <Link className="btn small seam" style={{ marginTop: ".75rem" }} href="/discover">
                  Explore Athlete Directory
                </Link>
              </div>
            ) : (
              <div className="stack" style={{ marginTop: ".75rem" }}>
                {shortlist.map((item) => {
                  const ath = item.athlete || athletes.find((a) => a.slug === item.athlete_slug) || {
                    name: item.athlete_slug.replace("-", " "),
                    role: "Athlete",
                    location: "India",
                    ageCategory: "Under 19",
                    stats: { runs: 0, wickets: 0 },
                  };

                  return (
                    <div key={item.athlete_slug} className="row between" style={{ padding: ".6rem 0", borderBottom: "1px solid var(--line)" }}>
                      <div className="row">
                        <Avatar name={ath.name} />
                        <div>
                          <strong>{ath.name}</strong>
                          <div className="muted small">
                            {ath.role} · {ath.location} · {ath.ageCategory}
                          </div>
                          {item.notes && (
                            <div className="small" style={{ fontStyle: "italic", marginTop: ".2rem", color: "var(--stump-lit)" }}>
                              &ldquo;{item.notes}&rdquo;
                            </div>
                          )}
                        </div>
                      </div>

                      <div className="row" style={{ gap: ".4rem", flexWrap: "nowrap" }}>
                        <button
                          type="button"
                          className="btn small"
                          onClick={() => {
                            setTargetAthleteSlug(item.athlete_slug);
                            setContactSubject(`Trial Evaluation Invitation: ${ath.name}`);
                          }}
                        >
                          Contact
                        </button>
                        <Link href={`/athletes/${item.athlete_slug}`} className="btn small secondary">
                          CV
                        </Link>
                        <button
                          type="button"
                          className="btn small secondary"
                          title="Remove from shortlist"
                          onClick={() => handleRemoveShortlist(item.athlete_slug)}
                        >
                          ✕
                        </button>
                      </div>
                    </div>
                  );
                })}
                <Link href="/discover" className="btn small secondary" style={{ marginTop: ".5rem" }}>
                  Find more athletes to shortlist
                </Link>
              </div>
            )}
          </section>

          {/* 2. Contact Requests Outreach Panel */}
          <section className="panel" aria-labelledby="outreach-head">
            <div className="row between">
              <h2 id="outreach-head">Trial &amp; Contact Requests Sent</h2>
              <span className="tag plain">{contactRequests.length} Requests</span>
            </div>
            <p className="muted small" style={{ marginTop: ".25rem" }}>
              Direct trial invitations and communication sent to emerging prospects.
            </p>

            {contactRequests.length === 0 ? (
              <div style={{ marginTop: ".75rem" }}>
                <p className="muted small">
                  No outreach requests sent yet. Click &quot;Contact&quot; on any shortlisted athlete to issue an evaluation invitation.
                </p>
              </div>
            ) : (
              <div className="stack" style={{ marginTop: ".75rem" }}>
                {contactRequests.map((cr) => (
                  <div key={cr.id} style={{ padding: ".6rem 0", borderBottom: "1px solid var(--line)" }}>
                    <div className="row between">
                      <strong>To: {cr.athlete_slug}</strong>
                      <span className={cr.status === "Accepted" ? "tag" : cr.status === "Declined" ? "tag seam" : "tag stump"}>
                        {cr.status}
                      </span>
                    </div>
                    <div style={{ fontWeight: 600, marginTop: ".25rem" }}>{cr.subject}</div>
                    <p className="small muted" style={{ marginTop: ".2rem" }}>
                      {cr.message}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </section>

          {/* Contact Request Composer Modal / Inline Panel */}
          {targetAthleteSlug && (
            <section className="panel stack" style={{ border: "2px solid var(--seam)" }}>
              <div className="row between">
                <h3>Contact Athlete: {targetAthleteSlug}</h3>
                <button type="button" className="btn small secondary" onClick={() => setTargetAthleteSlug(null)}>
                  Close
                </button>
              </div>
              <form onSubmit={handleSendContactRequest} className="stack">
                <label className="field">
                  <span>Subject</span>
                  <input
                    type="text"
                    value={contactSubject}
                    onChange={(e) => setContactSubject(e.target.value)}
                    required
                  />
                </label>
                <label className="field">
                  <span>Message &amp; Evaluation Details</span>
                  <textarea
                    rows={4}
                    value={contactMessage}
                    onChange={(e) => setContactMessage(e.target.value)}
                    placeholder="Specify trial dates, location, academy expectations..."
                    required
                  />
                </label>
                {contactError && <p role="alert" style={{ color: "var(--seam)", fontWeight: 600 }}>{contactError}</p>}
                <div className="row">
                  <button type="submit" className="btn seam" disabled={contactSending}>
                    {contactSending ? "Dispatching..." : "Send Trial Request"}
                  </button>
                  <button type="button" className="btn secondary" onClick={() => setTargetAthleteSlug(null)}>
                    Cancel
                  </button>
                </div>
              </form>
            </section>
          )}
        </div>

        <div className="stack">
          {/* 3. Athlete Discovery & Search Shortcuts */}
          <section className="panel" aria-labelledby="discover-head">
            <h2 id="discover-head">Talent Discovery Radar</h2>
            <p className="muted small" style={{ marginBottom: "1rem" }}>
              Filter emerging athletes by cricketing specialism and competition level:
            </p>
            <div className="chips">
              <Link href="/discover?role=Top-order+batter" className="chip">Top-order Batters</Link>
              <Link href="/discover?role=Fast+bowler" className="chip">Fast Bowlers</Link>
              <Link href="/discover?role=All-rounder" className="chip">All-rounders</Link>
              <Link href="/discover?age=Under+19" className="chip">Under 19 Cohort</Link>
              <Link href="/discover?level=State" className="chip">State Representatives</Link>
              <Link href="/discover?level=Academy" className="chip">Academy Prospects</Link>
            </div>
            <div className="row" style={{ marginTop: "1.25rem" }}>
              <Link className="btn small seam" href="/discover">
                Open Discovery Search
              </Link>
              <Link className="btn small secondary" href="/studio">
                Analyze Video in Studio
              </Link>
            </div>
          </section>

          {/* 4. Recently Viewed Athletes */}
          <section className="panel" aria-labelledby="viewed-head">
            <div className="row between">
              <h2 id="viewed-head">Recently Evaluated Players</h2>
              <span className="tag plain">Recent</span>
            </div>
            <div className="stack" style={{ marginTop: ".75rem" }}>
              {recentlyViewedAthletes.map((a) => (
                <div key={a.slug} className="row between" style={{ padding: ".4rem 0", borderBottom: "1px solid var(--line)" }}>
                  <div className="row">
                    <Avatar name={a.name} />
                    <div>
                      <strong>{a.name}</strong>
                      <div className="muted small">{a.role} · {a.level}</div>
                      <div className="muted small">
                        {a.stats.runs > 0 ? `${a.stats.runs} career runs` : `${a.stats.wickets} wickets (Econ ${a.stats.economy})`}
                      </div>
                    </div>
                  </div>
                  <Link href={`/athletes/${a.slug}`} className="btn small secondary">
                    View CV
                  </Link>
                </div>
              ))}
            </div>
            <Link className="btn small secondary" style={{ marginTop: "1rem" }} href="/discover">
              Search all emerging cricketers
            </Link>
          </section>

          {/* 5. Community Updates */}
          <section className="panel" aria-labelledby="community-scout">
            <h2 id="community-scout">Live Player Updates</h2>
            <div className="stack" style={{ marginTop: ".75rem" }}>
              {posts.slice(0, 2).map((p) => {
                const a = athletes.find((x) => x.slug === p.authorSlug) || { name: p.authorSlug };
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
