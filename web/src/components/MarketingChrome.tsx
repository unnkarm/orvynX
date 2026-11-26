import Link from "next/link";
import Logo from "@/components/Logo";

export function MarketingHeader() {
  return (
    <header className="site-head">
      <Link href="/" className="brand" aria-label="Orvyn home" style={{ textDecoration: "none" }}>
        <Logo variant="light" height={34} priority />
      </Link>
      <nav className="site-nav" aria-label="Landing navigation">
        <Link href="/#platform">How it works</Link>
        <Link href="/#performance">Performance evidence</Link>
        <Link href="/discover">Discover players</Link>
        <Link href="/opportunities">Opportunities</Link>
      </nav>
      <div className="row">
        <Link href="/auth" className="btn secondary small">Sign in</Link>
        <Link href="/auth?mode=signup" className="btn seam small">Get started</Link>
      </div>
    </header>
  );
}

export function MarketingFooter() {
  return (
    <footer className="footer">
      <div className="footer-grid">
        <div className="footer-col">
          <Link href="/" className="brand" aria-label="Orvyn home" style={{ textDecoration: "none", marginBottom: ".6rem" }}>
            <Logo variant="light" height={30} />
          </Link>
          <p className="muted small" style={{ maxWidth: "34ch" }}>
            Cricket talent discovery and evidence for emerging players, coaches, academies and scouts.
          </p>
        </div>

        <div className="footer-col">
          <h4>Platform</h4>
          <Link href="/discover">Discover players</Link>
          <Link href="/opportunities">Trials &amp; opportunities</Link>
          <Link href="/studio">Performance Studio</Link>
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
          <Link href="/#platform">Platform Architecture</Link>
          <Link href="/privacy">Privacy &amp; Video Integrity</Link>
          <Link href="/terms">Terms of Service</Link>
          <a href="mailto:support@orvyn.app" className="muted small">support@orvyn.app</a>
        </div>
      </div>

      <div className="row between" style={{ borderTop: "1px solid var(--line)", paddingTop: "1.25rem", marginTop: "1rem" }}>
        <span className="muted small">&copy; {new Date().getFullYear()} ORVYN Technologies. All rights reserved.</span>
        <span className="muted small">Cricket-first. Built for emerging players and the people evaluating them.</span>
      </div>
    </footer>
  );
}
