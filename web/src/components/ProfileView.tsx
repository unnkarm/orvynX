import Avatar from "./Avatar";
import { activeSport } from "@/lib/cricket";
import type { Athlete } from "@/lib/types";

export default function ProfileView({ athlete: a, own }: { athlete: Athlete; own?: boolean }) {
  const showBowling = a.bowlingStyle !== "Does not bowl";
  const stats = activeSport.statLabels.filter(
    (s) => showBowling || !["wickets", "economy"].includes(s.key),
  );

  return (
    <div className="stack-lg">
      <section className="panel">
        <div className="cv-head">
          <Avatar name={a.name} large />
          <div className="stack" style={{ gap: ".35rem" }}>
            <h1 style={{ fontSize: "clamp(1.9rem, 3.4vw, 2.7rem)" }}>{a.name}</h1>
            <div className="muted">
              {a.role} · {a.ageCategory} · {a.location}
            </div>
            <div className="row" style={{ gap: ".4rem" }}>
              <span className="tag">{a.level}</span>
              <span className="tag plain">{a.battingStyle}</span>
              {showBowling && <span className="tag plain">{a.bowlingStyle}</span>}
            </div>
          </div>
          <div className="row" style={{ marginLeft: "auto" }}>
            {own ? (
              <button className="btn secondary">Edit profile</button>
            ) : (
              <>
                <button className="btn">Follow</button>
                <button className="btn secondary">Connect</button>
              </>
            )}
          </div>
        </div>
        <p style={{ marginTop: "1rem", maxWidth: "66ch" }}>{a.bio}</p>
        {own && (
          <p className="small muted" style={{ marginTop: ".75rem" }}>
            Public link: <code>orvyn.app/athletes/{a.slug}</code>
          </p>
        )}
      </section>

      <section className="panel" aria-labelledby="stats">
        <h2 id="stats">Career statistics</h2>
        <div className="stat-row">
          {stats.map((s) => (
            <div className="stat" key={s.key}>
              <b>{(a.stats as unknown as Record<string, number>)[s.key]}</b>
              <span>{s.label}</span>
            </div>
          ))}
        </div>
        <p className="small muted" style={{ marginTop: ".75rem" }}>
          Statistics are entered by the athlete unless marked verified in achievements.
        </p>
      </section>

      <div className="grid-2" style={{ alignItems: "start" }}>
        <section className="panel" aria-labelledby="career">
          <h2 id="career">Career history</h2>
          <ul className="timeline">
            {a.career.map((c) => (
              <li key={c.team + c.from}>
                <strong>{c.team}</strong>
                <div className="muted small">
                  {c.kind} · {c.from} to {c.to}
                </div>
                {c.note && <p className="small">{c.note}</p>}
              </li>
            ))}
          </ul>
          <h3 style={{ margin: "1rem 0 .4rem" }}>Tournaments</h3>
          <div className="chips">
            {a.tournaments.map((t) => (
              <span key={t} className="tag plain">{t}</span>
            ))}
          </div>
        </section>

        <section className="panel" aria-labelledby="ach">
          <h2 id="ach">Achievements and certifications</h2>
          <div className="stack">
            {a.achievements.map((x) => (
              <div key={x.title}>
                <div className="row" style={{ gap: ".4rem" }}>
                  <span className={x.verified ? "tag" : "tag plain"}>{x.verified ? "Verified" : "Self-reported"}</span>
                  <span className="muted small">{x.year}</span>
                </div>
                <strong>{x.title}</strong>
                <div className="muted small">Issued by {x.issuer}</div>
              </div>
            ))}
          </div>
          {own && <button className="btn small secondary" style={{ marginTop: "1rem" }}>Add achievement or certificate</button>}
        </section>
      </div>
    </div>
  );
}
