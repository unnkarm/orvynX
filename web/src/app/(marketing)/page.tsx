import Link from "next/link";
import PoseFigure from "@/components/PoseFigure";

export default function Landing() {
  return (
    <>
      <header className="site-head">
        <Link href="/" className="brand" aria-label="Orvyn home">
          <b>Orvyn</b>
          <small>Cricket intelligence network</small>
        </Link>
        <div className="row">
          <Link href="/discover" className="btn secondary small">Discover athletes</Link>
          <Link href="/auth" className="btn small">Sign in</Link>
        </div>
      </header>

      <main>
        <section className="hero">
          <div>
            <h1>Your cricket, on the record.</h1>
            <p className="lede">
              Build a sporting CV, share match and training evidence, and be found by the scouts,
              coaches and clubs looking for players like you.
            </p>
            <div className="actions">
              <Link href="/auth?mode=signup" className="btn seam">Create your athlete profile</Link>
              <Link href="/discover" className="btn secondary">Search for athletes</Link>
            </div>
          </div>
          <figure className="stage" style={{ margin: 0 }}>
            <PoseFigure />
            <figcaption>
              Illustration of the joint tracking behind Performance Studio. Real analysis uses your
              own footage.
            </figcaption>
          </figure>
        </section>

        <section className="section" aria-labelledby="what">
          <h2 id="what">Five things, built for emerging cricketers</h2>
          <div className="pillars">
            <div>
              <h3>Athlete profile</h3>
              <p>Role, batting and bowling style, teams, career history, achievements and a public link you can share.</p>
            </div>
            <div>
              <h3>Community</h3>
              <p>Post match highlights and training updates, follow other players and keep up with your network.</p>
            </div>
            <div>
              <h3>Performance Studio</h3>
              <p>Upload batting or bowling footage and get a visual report of measurable movement indicators.</p>
            </div>
            <div>
              <h3>Discovery</h3>
              <p>Scouts filter by role, age category, location, level and verified achievements. No hidden ranking.</p>
            </div>
            <div>
              <h3>Opportunities</h3>
              <p>Trials, academy places, club recruitment, tournaments, scholarships and sponsorships, with one-click applications.</p>
            </div>
          </div>
        </section>

        <section className="section" aria-labelledby="honest">
          <div className="honest">
            <h3 id="honest">What the analysis can and cannot tell you</h3>
            <p>
              Performance Studio measures how your body moves on camera: head position, stance, front-foot
              travel and posture. These are candidate indicators for you and your coach to review. They are
              not a score for talent, and they have not yet been validated against coach-reviewed
              annotations. Good footage, taken from the right angle, matters more than anything else.
            </p>
          </div>
        </section>
      </main>

      <footer className="footer">Orvyn is in early development. Profiles and listings shown are sample data.</footer>
    </>
  );
}
