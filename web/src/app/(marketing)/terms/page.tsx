import type { Metadata } from "next";
import Link from "next/link";
import { MarketingFooter, MarketingHeader } from "@/components/MarketingChrome";

export const metadata: Metadata = {
  title: "Terms of Service",
  description:
    "Terms governing the use of ORVYN by athletes, scouts, coaches, academies, and sports organizations.",
};

export default function TermsPage() {
  return (
    <>
      <MarketingHeader />
      <main className="section" style={{ maxWidth: 860, margin: "0 auto", paddingTop: "2.5rem", paddingBottom: "4rem" }}>
        <div className="stack-lg">
          <div className="stack">
            <span className="tag">Legal &amp; Trust</span>
            <h1>Terms of Service</h1>
            <p className="muted">Last updated: November 25, 2026</p>
            <p className="lede">
              By creating an account or using ORVYN, you agree to these Terms of Service. Please read them carefully before publishing sporting records, applying for trials, or contacting athletes.
            </p>
          </div>

          <section className="panel stack">
            <h2>1. Eligibility &amp; Account Responsibility</h2>
            <p className="muted">
              You must provide accurate registration details and keep your login credentials secure. If you are under 18 years old, you may use ORVYN only with the involvement and consent of a parent or legal guardian.
            </p>
          </section>

          <section className="panel stack">
            <h2>2. Accuracy of Sporting Records &amp; Media</h2>
            <p className="muted">
              Athletes must represent their identity, statistics, career history, and uploaded footage truthfully. Self-reported statistics are labeled as such unless verified through an approved source. Uploading manipulated footage, impersonating another player, or falsifying certificates may result in account suspension.
            </p>
          </section>

          <section className="panel stack">
            <h2>3. Performance Studio AI Disclaimer</h2>
            <p className="muted">
              ORVYN Performance Studio provides computer-vision movement indicators for training and coaching support only. Metrics depend on camera angle, lighting, and video quality, and do not constitute medical advice, injury diagnosis, or a guarantee of selection.
            </p>
          </section>

          <section className="panel stack">
            <h2>4. Scouts, Coaches &amp; Organizations</h2>
            <p className="muted">
              Scouts, coaches, and organizations must use athlete profiles and contact tools strictly for legitimate sporting evaluation, coaching, trials, or recruitment. Automated scraping, spam, misleading trial listings, or unsolicited commercial solicitation are strictly prohibited.
            </p>
          </section>

          <section className="panel stack">
            <h2>5. Content Ownership &amp; Contact</h2>
            <p className="muted">
              You retain ownership of the videos, photos, and text you upload, granting ORVYN a limited license to host, process, and display content as configured by your visibility settings. For questions or takedown requests, email{" "}
              <a href="mailto:support@orvyn.app" style={{ textDecoration: "underline" }}>support@orvyn.app</a>.
            </p>
            <div>
              <Link href="/privacy" className="btn secondary small">Read Privacy Policy</Link>
            </div>
          </section>
        </div>
      </main>
      <MarketingFooter />
    </>
  );
}
