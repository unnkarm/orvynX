import Link from "next/link";
import PageHead from "@/components/PageHead";
import Avatar from "@/components/Avatar";
import { athleteBySlug, currentAthlete, opportunities, posts } from "@/lib/mock";

export const metadata = { title: "Home" };

const checklist = [
  { label: "Personal and sporting information", done: true },
  { label: "Role, batting and bowling style", done: true },
  { label: "Team and career history", done: true },
  { label: "Verified achievement", done: true },
  { label: "Upload a video to Performance Studio", done: false },
  { label: "Add a certificate", done: false },
];

export default function Dashboard() {
  const done = checklist.filter((c) => c.done).length;
  const pct = Math.round((done / checklist.length) * 100);
  const nextOps = [...opportunities]
    .filter((o) => o.reviewed && o.ageCategories.includes(currentAthlete.ageCategory))
    .sort((a, b) => a.deadline.localeCompare(b.deadline))
    .slice(0, 3);

  return (
    <>
      <PageHead title={`Welcome back, ${currentAthlete.name.split(" ")[0]}`} intro="Your profile, your network and the opportunities that suit you." />
      <div className="grid-2" style={{ alignItems: "start" }}>
        <div className="stack">
          <section className="panel" aria-labelledby="progress">
            <h2 id="progress">Profile progress: {pct}%</h2>
            <div className="progress" role="progressbar" aria-valuenow={pct} aria-valuemin={0} aria-valuemax={100} aria-label="Profile completion">
              <div style={{ width: `${pct}%` }} />
            </div>
            <ul style={{ listStyle: "none", padding: 0, margin: "1rem 0 0", display: "grid", gap: ".4rem" }}>
              {checklist.map((c) => (
                <li key={c.label} className="row" style={{ gap: ".5rem" }}>
                  <span className={c.done ? "tag" : "tag plain"}>{c.done ? "Done" : "To do"}</span>
                  {c.label}
                </li>
              ))}
            </ul>
            <div className="row" style={{ marginTop: "1rem" }}>
              <Link className="btn small" href="/studio">Upload footage</Link>
              <Link className="btn small secondary" href="/profile">Edit profile</Link>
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
            <Link className="btn small secondary" style={{ marginTop: "1rem" }} href="/opportunities">See all opportunities</Link>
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
          <Link className="btn small secondary" style={{ marginTop: "1rem" }} href="/community">Open community</Link>
        </section>
      </div>
    </>
  );
}
