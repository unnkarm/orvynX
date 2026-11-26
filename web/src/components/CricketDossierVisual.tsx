import Image from "next/image";

const sampleStats = [
  { value: "54", label: "Matches" },
  { value: "1,840", label: "Runs" },
  { value: "38.3", label: "Average" },
];

export default function CricketDossierVisual() {
  return (
    <figure className="dossier-visual">
      <div className="dossier-photo">
        <Image
          src="/cricket-batter.jpg"
          alt="Rohit Sharma batting in a match"
          fill
          priority
          sizes="(max-width: 860px) 100vw, 48vw"
          className="dossier-photo-image"
        />
        <div className="dossier-photo-top">
          <span>ORVYN / PLAYER FILE</span>
          <span className="dossier-photo-mark">CRICKET</span>
        </div>
        <span className="dossier-photo-index">01 — MATCH EVIDENCE</span>
      </div>

      <section className="dossier-card" aria-label="Illustrative athlete dossier">
        <div className="dossier-card-head">
          <span className="dossier-sample-label">Illustrative profile · sample data</span>
          <span className="dossier-age">U19</span>
        </div>
        <h2>Sample Player</h2>
        <p className="dossier-role">Right-hand batter <span>·</span> Sample Cricket Academy</p>

        <div className="dossier-stats" aria-label="Sample cricket statistics">
          {sampleStats.map((stat) => (
            <div key={stat.label}>
              <strong>{stat.value}</strong>
              <span>{stat.label}</span>
            </div>
          ))}
        </div>

        <div className="dossier-evidence">
          <span className="dossier-evidence-icon" aria-hidden="true">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M8 5.5v13l10-6.5-10-6.5Z" fill="currentColor" />
            </svg>
          </span>
          <span>
            <strong>Match footage</strong>
            <small>Evidence preview · sample only</small>
          </span>
          <span className="dossier-verification">Demo · unverified</span>
        </div>
      </section>

      <figcaption className="dossier-credit">
        Photo: <a href="https://commons.wikimedia.org/wiki/File:Rohit_Sharma_Batting.jpg">Bahnfrend</a>,
        {" "}<a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. Photo depicts Rohit Sharma;
        the sample profile and statistics are illustrative and are not associated with him.
      </figcaption>
    </figure>
  );
}
