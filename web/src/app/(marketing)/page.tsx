import Link from "next/link";
import CricketDossierVisual from "@/components/CricketDossierVisual";
import { MarketingFooter, MarketingHeader } from "@/components/MarketingChrome";

export default function Landing() {
  return (
    <>
      <MarketingHeader />

      <main>
        <section className="hero">
          <div>
            <span className="tag">Cricket talent discovery &amp; evidence</span>
            <h1 style={{ marginTop: ".8rem" }}>Talent is everywhere. Access isn&apos;t.</h1>
            <p className="lede">
              ORVYN helps emerging cricketers put their match experience and performance evidence on
              the record—and helps coaches, academies and scouts find players beyond their existing
              networks.
            </p>
            <p className="muted" style={{ marginTop: ".8rem" }}>
              Built for club, district, academy and college players working to be seen.
            </p>
            <div className="actions">
              <Link href="/auth?mode=signup" className="btn seam">Build your player profile</Link>
              <Link href="/discover" className="btn secondary">Discover cricketers</Link>
            </div>
          </div>
          <CricketDossierVisual />
        </section>

        <section className="section" id="platform" aria-labelledby="platform-heading">
          <h2 id="platform-heading">A clearer route from performance to opportunity</h2>
          <p className="muted" style={{ maxWidth: "66ch", marginBottom: "1.75rem" }}>
            Four connected tools for players building a credible record and the people evaluating
            emerging cricket talent.
          </p>
          <div className="pillars">
            <article className="panel">
              <span className="tag" style={{ marginBottom: ".6rem" }}>01 · Player evidence</span>
              <h3>A profile built for cricket</h3>
              <p>
                Bring your role, playing level, match statistics, achievements and footage together
                in one profile. Verified achievements are labeled, not blended into a made-up score.
              </p>
            </article>
            <article className="panel">
              <span className="tag stump" style={{ marginBottom: ".6rem" }}>02 · Performance evidence</span>
              <h3>Footage with context</h3>
              <p>
                Review sampled pose landmarks and movement measurements alongside the video, with
                detection quality and limitations visible. Analysis supports review; it does not
                grade cricket ability.
              </p>
            </article>
            <article className="panel">
              <span className="tag seam" style={{ marginBottom: ".6rem" }}>03 · Talent discovery</span>
              <h3>Search beyond your network</h3>
              <p>
                Find players by location, role, age group, playing level, batting or bowling style,
                statistics and verified achievements. Evaluators can save prospects to a shortlist.
              </p>
            </article>
            <article className="panel">
              <span className="tag plain" style={{ marginBottom: ".6rem" }}>04 · Opportunities</span>
              <h3>A next step, not a dead end</h3>
              <p>
                Find cricket trials, academy admissions, club recruitment and tournaments, then
                apply through a structured listing.
              </p>
            </article>
          </div>
        </section>

        <section className="section" id="how-it-works" aria-labelledby="how-heading">
          <h2 id="how-heading">A practical workflow for both sides</h2>
          <div className="grid-2">
            <article className="step-card">
              <span className="tag">For players</span>
              <h3>Build your record progressively</h3>
              <p className="muted">
                Start with your cricket role, age group and location. Add playing history, match
                evidence and footage as you go, then use your profile to apply for relevant
                opportunities.
              </p>
              <Link href="/auth?mode=signup" className="btn seam small" style={{ alignSelf: "start" }}>
                Start your profile
              </Link>
            </article>
            <article className="step-card">
              <span className="tag stump">For evaluators</span>
              <h3>Move from search to shortlist</h3>
              <p className="muted">
                Filter cricket profiles against the role, level, age group and statistics you need.
                Review the information shown on each profile and save players for follow-up.
              </p>
              <Link href="/discover" className="btn secondary small" style={{ alignSelf: "start" }}>
                Explore player discovery
              </Link>
            </article>
          </div>
        </section>

        <section className="section" id="performance" aria-labelledby="performance-heading">
          <div className="honest">
            <h2 id="performance-heading" style={{ marginBottom: ".6rem" }}>
              Evidence first. No invented talent score.
            </h2>
            <p>
              Performance Studio reports pose detections and image-plane movement measurements from
              sampled video frames. Frame coverage, detection confidence and unavailable measurements
              help explain what the system observed. Camera angle, occlusion and other limits affect
              the result; it is not a biomechanical diagnosis, coaching verdict or prediction of
              selection.
            </p>
            <p style={{ marginTop: ".8rem" }}>
              <Link href="/studio">See how Performance Studio works</Link>
            </p>
          </div>
        </section>

        <section className="section" aria-labelledby="focus-heading">
          <div
            className="panel"
            style={{ background: "var(--outfield-deep)", color: "#e8f0ea", border: "none" }}
          >
            <span
              className="tag"
              style={{ background: "rgba(255,255,255,0.15)", color: "#fff", marginBottom: ".6rem" }}
            >
              One sport. A focused start.
            </span>
            <h2 id="focus-heading" style={{ color: "#fff", marginBottom: ".5rem" }}>
              Cricket first.
            </h2>
            <p style={{ maxWidth: "64ch", color: "#d4e2d8" }}>
              ORVYN is focused on emerging cricketers who have skill and match experience but
              limited access to scouting networks. The priority is useful profiles, credible
              evidence and real pathways—not a general-purpose sports social feed.
            </p>
          </div>
        </section>

        <section
          className="section"
          style={{ textAlign: "center", padding: "3.5rem 1rem" }}
          aria-labelledby="cta-heading"
        >
          <h2 id="cta-heading" style={{ margin: "0 auto .75rem" }}>
            Put your cricket experience on the record.
          </h2>
          <p className="muted" style={{ maxWidth: "52ch", margin: "0 auto 1.5rem" }}>
            Create a structured profile, share the evidence you have and find your next opportunity.
          </p>
          <div className="row" style={{ justifyContent: "center" }}>
            <Link href="/auth?mode=signup" className="btn seam">Build your player profile</Link>
            <Link href="/opportunities" className="btn secondary">Find opportunities</Link>
          </div>
        </section>
      </main>

      <MarketingFooter />
    </>
  );
}
