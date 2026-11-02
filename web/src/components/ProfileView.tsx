"use client";

import { useState } from "react";
import Avatar from "./Avatar";
import { activeSport } from "@/lib/cricket";
import type { Achievement, Athlete, PlayingLevel } from "@/lib/types";

const LEVELS: PlayingLevel[] = ["School", "Club", "District", "State", "Academy", "Professional"];

export default function ProfileView({ athlete: initialAthlete, own }: { athlete: Athlete; own?: boolean }) {
  const [athlete, setAthlete] = useState<Athlete>(initialAthlete);
  const [isEditing, setIsEditing] = useState(false);
  const [isAddingAch, setIsAddingAch] = useState(false);
  const [following, setFollowing] = useState(false);
  const [connected, setConnected] = useState(false);
  const [statusMessage, setStatusMessage] = useState("");

  // Edit profile form state
  const [editBio, setEditBio] = useState(athlete.bio);
  const [editLocation, setEditLocation] = useState(athlete.location);
  const [editRole, setEditRole] = useState(athlete.role);
  const [editLevel, setEditLevel] = useState<PlayingLevel>(athlete.level);
  const [editBatting, setEditBatting] = useState(athlete.battingStyle);
  const [editBowling, setEditBowling] = useState(athlete.bowlingStyle);
  const [editRuns, setEditRuns] = useState(athlete.stats.runs);
  const [editMatches, setEditMatches] = useState(athlete.stats.matches);
  const [editBattingAvg, setEditBattingAvg] = useState(athlete.stats.battingAvg);
  const [editStrikeRate, setEditStrikeRate] = useState(athlete.stats.strikeRate);
  const [editWickets, setEditWickets] = useState(athlete.stats.wickets);
  const [editEconomy, setEditEconomy] = useState(athlete.stats.economy);

  // Add achievement form state
  const [achTitle, setAchTitle] = useState("");
  const [achYear, setAchYear] = useState(new Date().getFullYear());
  const [achIssuer, setAchIssuer] = useState("");
  const [achVerified, setAchVerified] = useState(false);

  const battingGroup = activeSport.styleGroups.find((g) => g.key === "battingStyle")!;
  const bowlingGroup = activeSport.styleGroups.find((g) => g.key === "bowlingStyle")!;

  const showBowling = athlete.bowlingStyle !== "Does not bowl";
  const stats = activeSport.statLabels.filter(
    (s) => showBowling || !["wickets", "economy"].includes(s.key),
  );

  async function handleSaveProfile(e: React.FormEvent) {
    e.preventDefault();
    const updatedStats = {
      ...athlete.stats,
      runs: Number(editRuns),
      matches: Number(editMatches),
      battingAvg: Number(editBattingAvg),
      strikeRate: Number(editStrikeRate),
      wickets: Number(editWickets),
      economy: Number(editEconomy),
    };

    const updatedAthlete: Athlete = {
      ...athlete,
      bio: editBio,
      location: editLocation,
      role: editRole,
      level: editLevel,
      battingStyle: editBatting,
      bowlingStyle: editBowling,
      stats: updatedStats,
    };

    setAthlete(updatedAthlete);
    setIsEditing(false);
    setStatusMessage("Profile updated successfully.");
    setTimeout(() => setStatusMessage(""), 4000);

    try {
      const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
      await fetch(`${base}/api/v1/athletes/${athlete.slug}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          bio: editBio,
          location: editLocation,
          role: editRole,
          level: editLevel,
          battingStyle: editBatting,
          bowlingStyle: editBowling,
          stats: updatedStats,
        }),
      });
    } catch {
      /* local state remains updated */
    }
  }

  async function handleAddAchievement(e: React.FormEvent) {
    e.preventDefault();
    if (!achTitle.trim() || !achIssuer.trim()) return;

    const newAch: Achievement = {
      title: achTitle.trim(),
      year: Number(achYear),
      issuer: achIssuer.trim(),
      verified: achVerified,
    };

    setAthlete((prev) => ({
      ...prev,
      achievements: [newAch, ...prev.achievements],
    }));

    setIsAddingAch(false);
    setAchTitle("");
    setAchIssuer("");
    setAchVerified(false);
    setStatusMessage("Achievement added.");
    setTimeout(() => setStatusMessage(""), 4000);

    try {
      const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
      await fetch(`${base}/api/v1/athletes/${athlete.slug}/achievements`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(newAch),
      });
    } catch {
      /* local state remains updated */
    }
  }

  function toggleFollow() {
    setFollowing((f) => {
      const next = !f;
      setAthlete((a) => ({ ...a, followers: a.followers + (next ? 1 : -1) }));
      return next;
    });
  }

  return (
    <div className="stack-lg">
      {statusMessage && (
        <div className="panel" style={{ background: "var(--outfield-tint)", border: "1px solid var(--outfield)" }}>
          <strong style={{ color: "var(--outfield-deep)" }}>{statusMessage}</strong>
        </div>
      )}

      {/* Profile Overview Card */}
      <section className="panel">
        <div className="cv-head">
          <Avatar name={athlete.name} large />
          <div className="stack" style={{ gap: ".35rem" }}>
            <h1 style={{ fontSize: "clamp(1.9rem, 3.4vw, 2.7rem)" }}>{athlete.name}</h1>
            <div className="muted">
              {athlete.role} · {athlete.ageCategory} · {athlete.location}
            </div>
            <div className="row" style={{ gap: ".4rem" }}>
              <span className="tag">{athlete.level}</span>
              <span className="tag plain">{athlete.battingStyle}</span>
              {showBowling && <span className="tag plain">{athlete.bowlingStyle}</span>}
              <span className="tag stump">{athlete.followers} Followers</span>
            </div>
          </div>
          <div className="row" style={{ marginLeft: "auto" }}>
            {own ? (
              <button
                type="button"
                className="btn secondary"
                onClick={() => setIsEditing(!isEditing)}
              >
                {isEditing ? "Cancel editing" : "Edit profile"}
              </button>
            ) : (
              <>
                <button
                  type="button"
                  className={following ? "btn seam" : "btn"}
                  onClick={toggleFollow}
                >
                  {following ? "Following" : "Follow"}
                </button>
                <button
                  type="button"
                  className="btn secondary"
                  onClick={() => setConnected(!connected)}
                >
                  {connected ? "Connected" : "Connect"}
                </button>
              </>
            )}
          </div>
        </div>

        <p style={{ marginTop: "1rem", maxWidth: "66ch" }}>{athlete.bio}</p>

        {own && (
          <p className="small muted" style={{ marginTop: ".75rem" }}>
            Public link: <code>orvyn.app/athletes/{athlete.slug}</code>
          </p>
        )}
      </section>

      {/* Edit Profile Form (When Active) */}
      {isEditing && (
        <section className="panel stack" aria-labelledby="edit-heading">
          <h2 id="edit-heading">Edit Sporting Profile</h2>
          <form className="stack" onSubmit={handleSaveProfile}>
            <div className="grid-2">
              <label className="field">
                <span>Location</span>
                <input
                  type="text"
                  value={editLocation}
                  onChange={(e) => setEditLocation(e.target.value)}
                  required
                />
              </label>

              <label className="field">
                <span>Playing Role</span>
                <select value={editRole} onChange={(e) => setEditRole(e.target.value)}>
                  {activeSport.roles.map((r) => (
                    <option key={r} value={r}>{r}</option>
                  ))}
                </select>
              </label>
            </div>

            <div className="grid-3">
              <label className="field">
                <span>Playing Level</span>
                <select value={editLevel} onChange={(e) => setEditLevel(e.target.value as PlayingLevel)}>
                  {LEVELS.map((lvl) => (
                    <option key={lvl} value={lvl}>{lvl}</option>
                  ))}
                </select>
              </label>

              <label className="field">
                <span>Batting Style</span>
                <select value={editBatting} onChange={(e) => setEditBatting(e.target.value)}>
                  {battingGroup.options.map((opt) => (
                    <option key={opt} value={opt}>{opt}</option>
                  ))}
                </select>
              </label>

              <label className="field">
                <span>Bowling Style</span>
                <select value={editBowling} onChange={(e) => setEditBowling(e.target.value)}>
                  {bowlingGroup.options.map((opt) => (
                    <option key={opt} value={opt}>{opt}</option>
                  ))}
                </select>
              </label>
            </div>

            <label className="field">
              <span>Career Summary / Bio</span>
              <textarea
                value={editBio}
                onChange={(e) => setEditBio(e.target.value)}
                rows={3}
              />
            </label>

            <h3 style={{ marginTop: ".5rem" }}>Career Statistics</h3>
            <div className="grid-3">
              <label className="field">
                <span>Matches</span>
                <input
                  type="number"
                  min="0"
                  value={editMatches}
                  onChange={(e) => setEditMatches(Number(e.target.value))}
                />
              </label>

              <label className="field">
                <span>Runs</span>
                <input
                  type="number"
                  min="0"
                  value={editRuns}
                  onChange={(e) => setEditRuns(Number(e.target.value))}
                />
              </label>

              <label className="field">
                <span>Batting Average</span>
                <input
                  type="number"
                  step="0.01"
                  min="0"
                  value={editBattingAvg}
                  onChange={(e) => setEditBattingAvg(Number(e.target.value))}
                />
              </label>

              <label className="field">
                <span>Strike Rate</span>
                <input
                  type="number"
                  step="0.1"
                  min="0"
                  value={editStrikeRate}
                  onChange={(e) => setEditStrikeRate(Number(e.target.value))}
                />
              </label>

              <label className="field">
                <span>Wickets</span>
                <input
                  type="number"
                  min="0"
                  value={editWickets}
                  onChange={(e) => setEditWickets(Number(e.target.value))}
                />
              </label>

              <label className="field">
                <span>Economy</span>
                <input
                  type="number"
                  step="0.01"
                  min="0"
                  value={editEconomy}
                  onChange={(e) => setEditEconomy(Number(e.target.value))}
                />
              </label>
            </div>

            <div className="row" style={{ marginTop: "1rem" }}>
              <button type="submit" className="btn seam">Save changes</button>
              <button type="button" className="btn secondary" onClick={() => setIsEditing(false)}>Cancel</button>
            </div>
          </form>
        </section>
      )}

      {/* Statistics Card */}
      <section className="panel" aria-labelledby="stats">
        <h2 id="stats">Career statistics</h2>
        <div className="stat-row">
          {stats.map((s) => (
            <div className="stat" key={s.key}>
              <b>{(athlete.stats as unknown as Record<string, number>)[s.key]}</b>
              <span>{s.label}</span>
            </div>
          ))}
        </div>
        <p className="small muted" style={{ marginTop: ".75rem" }}>
          Statistics are self-reported by the athlete unless verified through official tournament scoresheets.
        </p>
      </section>

      <div className="grid-2" style={{ alignItems: "start" }}>
        {/* Career Timeline */}
        <section className="panel" aria-labelledby="career">
          <h2 id="career">Career history</h2>
          <ul className="timeline">
            {athlete.career.map((c) => (
              <li key={c.team + c.from}>
                <strong>{c.team}</strong>
                <div className="muted small">
                  {c.kind} · {c.from} to {c.to}
                </div>
                {c.note && <p className="small">{c.note}</p>}
              </li>
            ))}
          </ul>
          <h3 style={{ margin: "1.25rem 0 .4rem" }}>Tournaments Played</h3>
          <div className="chips">
            {athlete.tournaments.map((t) => (
              <span key={t} className="tag plain">{t}</span>
            ))}
          </div>
        </section>

        {/* Achievements and Credentials */}
        <section className="panel" aria-labelledby="ach">
          <div className="row between">
            <h2 id="ach">Achievements &amp; Certificates</h2>
            {own && (
              <button
                type="button"
                className="btn small secondary"
                onClick={() => setIsAddingAch(!isAddingAch)}
              >
                {isAddingAch ? "Cancel" : "+ Add"}
              </button>
            )}
          </div>

          {isAddingAch && (
            <form className="stack" onSubmit={handleAddAchievement} style={{ margin: "1rem 0", padding: "1rem", background: "var(--chalk)", borderRadius: "var(--r-sm)" }}>
              <h4>Add New Achievement or Certificate</h4>
              <label className="field">
                <span>Achievement Title</span>
                <input
                  type="text"
                  placeholder="e.g. Player of the Tournament"
                  value={achTitle}
                  onChange={(e) => setAchTitle(e.target.value)}
                  required
                />
              </label>

              <div className="grid-2">
                <label className="field">
                  <span>Year</span>
                  <input
                    type="number"
                    min="1990"
                    max="2035"
                    value={achYear}
                    onChange={(e) => setAchYear(Number(e.target.value))}
                    required
                  />
                </label>

                <label className="field">
                  <span>Issuing Body / Club</span>
                  <input
                    type="text"
                    placeholder="e.g. CAB / State Association"
                    value={achIssuer}
                    onChange={(e) => setAchIssuer(e.target.value)}
                    required
                  />
                </label>
              </div>

              <div className="row" style={{ gap: ".5rem" }}>
                <input
                  type="checkbox"
                  id="verified-check"
                  checked={achVerified}
                  onChange={(e) => setAchVerified(e.target.checked)}
                />
                <label htmlFor="verified-check" className="small">
                  Supported by verifiable documentation / certificate
                </label>
              </div>

              <div className="row">
                <button type="submit" className="btn small seam">Save achievement</button>
                <button type="button" className="btn small secondary" onClick={() => setIsAddingAch(false)}>Cancel</button>
              </div>
            </form>
          )}

          <div className="stack" style={{ marginTop: "1rem" }}>
            {athlete.achievements.map((x) => (
              <div key={x.title + x.year}>
                <div className="row" style={{ gap: ".4rem" }}>
                  <span className={x.verified ? "tag" : "tag plain"}>
                    {x.verified ? "Verified" : "Self-reported"}
                  </span>
                  <span className="muted small">{x.year}</span>
                </div>
                <strong>{x.title}</strong>
                <div className="muted small">Issued by {x.issuer}</div>
              </div>
            ))}
          </div>

          {own && !isAddingAch && (
            <button
              type="button"
              className="btn small secondary"
              style={{ marginTop: "1.25rem" }}
              onClick={() => setIsAddingAch(true)}
            >
              Add achievement or certificate
            </button>
          )}
        </section>
      </div>
    </div>
  );
}
