import type { Metadata } from "next";
import Link from "next/link";
import { MarketingFooter, MarketingHeader } from "@/components/MarketingChrome";

export const metadata: Metadata = {
  title: "Privacy Policy & Video Integrity",
  description:
    "How ORVYN collects, protects, and processes athlete profiles, private Performance Studio videos, and biomechanical pose data.",
};

export default function PrivacyPage() {
  return (
    <>
      <MarketingHeader />
      <main className="section" style={{ maxWidth: 860, margin: "0 auto", paddingTop: "2.5rem", paddingBottom: "4rem" }}>
        <div className="stack-lg">
          <div className="stack">
            <span className="tag">Legal &amp; Trust</span>
            <h1>Privacy Policy &amp; Video Integrity</h1>
            <p className="muted">Last updated: November 25, 2026</p>
            <p className="lede">
              ORVYN is built around athlete ownership and evidence integrity. This policy explains what information we collect, how private training videos are analyzed, and how you control your sporting record.
            </p>
          </div>

          <section className="panel stack">
            <h2>1. Information We Collect</h2>
            <p className="muted">
              We collect account credentials (name, email address, hashed password, and role), sporting profile details (playing role, match statistics, career history, achievements, and location), community posts, trial applications, and scout/organization contact interactions.
            </p>
          </section>

          <section className="panel stack">
            <h2>2. Performance Studio Videos &amp; Pose Landmarks</h2>
            <p className="muted">
              Videos uploaded to Performance Studio are treated as private by default. Our computer-vision pipeline extracts skeletal pose landmarks and movement indicators (such as head stability, trunk lean, and knee flexion) solely to generate your analysis report.
            </p>
            <p className="muted">
              Private Studio clips are not published to the public Athlete Discovery feed unless you explicitly choose to share media in a community post or public profile. Deleting a video from Performance Studio deletes its stored video file, annotated frames, and derived analysis records.
            </p>
          </section>

          <section className="panel stack">
            <h2>3. Profile Visibility &amp; Youth Athlete Protection</h2>
            <p className="muted">
              Athletes can control whether their profile is publicly discoverable, whether their age or date of birth is displayed, and which contact requests they accept or decline.
            </p>
            <p className="muted">
              Athletes under the age of 18 must register and share public sporting records or attend trials with parent or legal guardian consent. Direct contact requests from scouts or organizations are logged on-platform for accountability.
            </p>
          </section>

          <section className="panel stack">
            <h2>4. Data Sharing &amp; Security</h2>
            <p className="muted">
              We do not sell athlete personal data or private practice footage to third parties. Public profile information is visible to scouts, coaches, and organizations using the discovery directory, and trial applications are shared with the hosting organization.
            </p>
          </section>

          <section className="panel stack">
            <h2>5. Your Rights &amp; Data Deletion</h2>
            <p className="muted">
              You may access, update, or delete your profile data, posts, and Performance Studio videos at any time. To request full account deletion or raise a privacy concern, contact{" "}
              <a href="mailto:support@orvyn.app" style={{ textDecoration: "underline" }}>support@orvyn.app</a>.
            </p>
            <div>
              <Link href="/terms" className="btn secondary small">Read Terms of Service</Link>
            </div>
          </section>
        </div>
      </main>
      <MarketingFooter />
    </>
  );
}
