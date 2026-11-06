import Link from "next/link";
import PoseFigure from "@/components/PoseFigure";
import Logo from "@/components/Logo";

export default function Landing() {
  return (
    <>
      <header className="site-head">
        <Link href="/" className="brand" aria-label="Orvyn home" style={{ textDecoration: "none" }}>
          <Logo variant="light" height={34} priority />
        </Link>
        <nav className="site-nav" aria-label="Landing navigation">
          <a href="#platform">Platform</a>
          <a href="#performance">Performance Intelligence</a>
          <Link href="/discover">Discover Athletes</Link>
          <Link href="/opportunities">Opportunities</Link>
        </nav>
        <div className="row">
          <Link href="/auth" className="btn secondary small">Sign in</Link>
          <Link href="/auth?mode=signup" className="btn seam small">Get started</Link>
        </div>
      </header>

      <main>
        {/* Hero Section */}
        <section className="hero">
          <div>
            <h1>Your Talent Deserves to Be Seen.</h1>
            <p className="lede">
              Build your sporting identity, showcase performance, connect with the right people,
              and discover opportunities through one intelligent athlete platform.
            </p>
            <div className="actions">
              <Link href="/auth?mode=signup" className="btn seam">Build Your Athlete Profile</Link>
              <Link href="/discover" className="btn secondary">Explore the Platform</Link>
            </div>
          </div>
          <figure className="stage" style={{ margin: 0 }}>
            <PoseFigure />
            <figcaption>
              Joint tracking and biomechanical landmarks behind Performance Studio. Real analysis runs directly on your practice footage.
            </figcaption>
          </figure>
        </section>

        {/* Core Pillars */}
        <section className="section" id="platform" aria-labelledby="pillars-heading">
          <h2 id="pillars-heading">Four pillars of the ORVYN platform</h2>
          <p className="muted" style={{ maxWidth: "66ch", marginBottom: "1.75rem" }}>
            A unified digital ecosystem engineered to bring transparency, evidence, and merit-based discovery to sport.
          </p>
          <div className="pillars">
            <div className="panel">
              <span className="tag" style={{ marginBottom: ".6rem" }}>Pillar 1</span>
              <h3>Athlete Identity</h3>
              <p>
                A comprehensive digital sporting CV: role, batting and bowling styles, match statistics, tournament history, and shareable public links.
              </p>
            </div>
            <div className="panel">
              <span className="tag stump" style={{ marginBottom: ".6rem" }}>Pillar 2</span>
              <h3>Performance Intelligence</h3>
              <p>
                Computer-vision analysis of practice and match clips to extract objective movement indicators—head stability, posture, and foot travel.
              </p>
            </div>
            <div className="panel">
              <span className="tag seam" style={{ marginBottom: ".6rem" }}>Pillar 3</span>
              <h3>Talent Discovery</h3>
              <p>
                A transparent directory for coaches, scouts, and academies to filter emerging talent by genuine playing metrics without algorithmic bias.
              </p>
            </div>
            <div className="panel">
              <span className="tag plain" style={{ marginBottom: ".6rem" }}>Pillar 4</span>
              <h3>Opportunities &amp; Networking</h3>
              <p>
                Direct access to verified academy admissions, trials, club recruitment, scholarships, and peer community discussions.
              </p>
            </div>
          </div>
        </section>

        {/* How ORVYN Works */}
        <section className="section" aria-labelledby="how-it-works">
          <h2 id="how-it-works">How ORVYN works</h2>
          <p className="muted" style={{ maxWidth: "66ch", marginBottom: "1.75rem" }}>
            The journey from grassroots practice to recognized opportunity.
          </p>
          <div className="grid-2">
            <div className="step-card">
              <div className="row" style={{ gap: ".75rem" }}>
                <span className="step-num">1</span>
                <h3>Create Your Profile</h3>
              </div>
              <p className="muted">
                Record your playing role, batting and bowling preferences, age category, team history, and self-reported or verified tournament achievements.
              </p>
            </div>
            <div className="step-card">
              <div className="row" style={{ gap: ".75rem" }}>
                <span className="step-num">2</span>
                <h3>Showcase Your Performance</h3>
              </div>
              <p className="muted">
                Upload batting video footage to Performance Studio for automated joint landmark extraction, posture evaluation, and delivery consistency metrics.
              </p>
            </div>
            <div className="step-card">
              <div className="row" style={{ gap: ".75rem" }}>
                <span className="step-num">3</span>
                <h3>Get Discovered</h3>
              </div>
              <p className="muted">
                Appear in direct talent searches where scouts, academies, and coaches evaluate talent based on clear athletic evidence rather than social hype.
              </p>
            </div>
            <div className="step-card">
              <div className="row" style={{ gap: ".75rem" }}>
                <span className="step-num">4</span>
                <h3>Access Opportunities</h3>
              </div>
              <p className="muted">
                Apply directly to open club trials, academy intakes, competitive tournaments, and merit-reviewed scholarships with your unified sporting CV.
              </p>
            </div>
          </div>
        </section>

        {/* Performance Intelligence & Honest Boundaries */}
        <section className="section" id="performance" aria-labelledby="performance-heading">
          <h2 id="performance-heading">Performance Intelligence: Grounded in Evidence</h2>
          <p className="muted" style={{ maxWidth: "66ch", marginBottom: "1.5rem" }}>
            Our vision pipeline uses MediaPipe and OpenCV to calculate measurable physical movement indicators across video frames.
          </p>

          <div className="grid-3" style={{ marginBottom: "1.5rem" }}>
            <div className="panel">
              <span className="tag plain" style={{ marginBottom: ".5rem" }}>Indicator 1</span>
              <h4>Head Position &amp; Stability</h4>
              <p className="small muted">
                Measures horizontal and vertical head movement variance during stroke execution. Stable head positioning correlates with balanced shot timing.
              </p>
            </div>
            <div className="panel">
              <span className="tag plain" style={{ marginBottom: ".5rem" }}>Indicator 2</span>
              <h4>Posture &amp; Upper-Body Alignment</h4>
              <p className="small muted">
                Evaluates torso inclination, spine-to-hip alignment, and shoulder tilt at the instant of front-foot strike and impact.
              </p>
            </div>
            <div className="panel">
              <span className="tag plain" style={{ marginBottom: ".5rem" }}>Indicator 3</span>
              <h4>Front-Foot Travel &amp; Stance Width</h4>
              <p className="small muted">
                Calculates stride length relative to standing height and front ankle extension into the line of the delivery.
              </p>
            </div>
          </div>

          <div className="honest">
            <h3 id="honest">Clear boundaries: what the analysis is and isn't</h3>
            <p>
              Performance Studio provides candidate movement indicators for athletes and coaches to review. It is not an automated score of cricketing ability, does not guarantee team selection, and does not replace the expertise of an accredited coach. Reliable indicators depend entirely on steady, well-lit, side-on camera footage.
            </p>
          </div>
        </section>

        {/* Athlete & Scout Ecosystem */}
        <section className="section" aria-labelledby="ecosystem-heading">
          <h2 id="ecosystem-heading">An ecosystem for every sports stakeholder</h2>
          <p className="muted" style={{ maxWidth: "66ch", marginBottom: "1.75rem" }}>
            Tailored tools designed for the people who train, scout, recruit, and manage sporting talent.
          </p>
          <div className="grid-2">
            <div className="panel">
              <h3>Athletes</h3>
              <p className="muted" style={{ marginTop: ".35rem" }}>
                Build an authenticated digital record of your career, showcase biomechanical video evidence, connect with peers, and get noticed by recruiters beyond your immediate district.
              </p>
            </div>
            <div className="panel">
              <h3>Coaches &amp; Scouts</h3>
              <p className="muted" style={{ marginTop: ".35rem" }}>
                Discover emerging prospects using direct filters (role, age category, level, stats) and evaluate technical mechanics frame-by-frame with reliable movement indicators.
              </p>
            </div>
            <div className="panel">
              <h3>Clubs &amp; Academies</h3>
              <p className="muted" style={{ marginTop: ".35rem" }}>
                Publish recruitment notices, trials, and scholarship listings. Review inbound athlete applications in a structured applicant tracking workflow.
              </p>
            </div>
            <div className="panel">
              <h3>Sports Organizations</h3>
              <p className="muted" style={{ marginTop: ".35rem" }}>
                Standardize athlete records, verify tournament participation credentials, and support fair, meritocratic pathways from grassroots academies to state representation.
              </p>
            </div>
          </div>
        </section>

        {/* Sports Expansion */}
        <section className="section" aria-labelledby="expansion-heading">
          <div className="panel" style={{ background: "var(--outfield-deep)", color: "#e8f0ea", border: "none" }}>
            <span className="tag" style={{ background: "rgba(255,255,255,0.15)", color: "#fff", marginBottom: ".6rem" }}>
              Sport Architecture
            </span>
            <h2 id="expansion-heading" style={{ color: "#fff", marginBottom: ".5rem" }}>
              Cricket first. Built for all sports.
            </h2>
            <p style={{ maxWidth: "64ch", color: "#d4e2d8", marginBottom: "1rem" }}>
              ORVYN launches with cricket as its initial focus, complete with sport-specific roles, batting and bowling metrics, and batting biomechanics. The platform core is architected to be sport-agnostic, ready to expand into football and other athletic disciplines in future releases.
            </p>
            <p className="small" style={{ opacity: 0.8 }}>
              * Cricket features are currently live in the MVP. Additional sports are currently under active architectural development.
            </p>
          </div>
        </section>

        {/* Final CTA */}
        <section className="section" style={{ textAlign: "center", padding: "3.5rem 1rem" }} aria-labelledby="cta-heading">
          <h2 id="cta-heading" style={{ margin: "0 auto .75rem" }}>
            Ready to put your talent on the record?
          </h2>
          <p className="muted" style={{ maxWidth: "52ch", margin: "0 auto 1.5rem" }}>
            Join athletes, coaches, scouts, and academies on ORVYN. Create your profile in minutes.
          </p>
          <div className="row" style={{ justifyContent: "center" }}>
            <Link href="/auth?mode=signup" className="btn seam">Build Your Athlete Profile</Link>
            <Link href="/discover" className="btn secondary">Explore Talent Directory</Link>
          </div>
        </section>
      </main>

      {/* Complete Footer */}
      <footer className="footer">
        <div className="footer-grid">
          <div className="footer-col">
            <Link href="/" className="brand" aria-label="Orvyn home" style={{ textDecoration: "none", marginBottom: ".6rem" }}>
              <Logo variant="light" height={30} />
            </Link>
            <p className="muted small" style={{ maxWidth: "34ch" }}>
              Talent. Evidence. Opportunity. An intelligent platform connecting sporting identity, performance evidence, and career pathways.
            </p>
          </div>

          <div className="footer-col">
            <h4>Platform</h4>
            <Link href="/discover">Discover Athletes</Link>
            <Link href="/opportunities">Opportunities &amp; Trials</Link>
            <Link href="/studio">Performance Studio</Link>
            <Link href="/community">Athlete Community</Link>
          </div>

          <div className="footer-col">
            <h4>Stakeholders</h4>
            <Link href="/auth?mode=signup">For Athletes</Link>
            <Link href="/discover">For Scouts &amp; Coaches</Link>
            <Link href="/organization">For Academies &amp; Clubs</Link>
            <Link href="/auth">Organization Portal</Link>
          </div>

          <div className="footer-col">
            <h4>About &amp; Legal</h4>
            <Link href="/auth">Sign In</Link>
            <a href="#platform">Platform Architecture</a>
            <a href="#performance">Privacy &amp; Video Integrity</a>
            <span className="muted small">Terms of Service</span>
            <span className="muted small">support@orvyn.app</span>
          </div>
        </div>

        <div className="row between" style={{ borderTop: "1px solid var(--line)", paddingTop: "1.25rem", marginTop: "1rem" }}>
          <span className="muted small">&copy; {new Date().getFullYear()} ORVYN Technologies. All rights reserved.</span>
          <span className="muted small">Cricket MVP. Profiles and listings shown contain demonstration and test data.</span>
        </div>
      </footer>
    </>
  );
}
