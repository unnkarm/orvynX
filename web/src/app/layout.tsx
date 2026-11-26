import type { Metadata } from "next";
import "@fontsource-variable/bricolage-grotesque/wdth.css";
import "@fontsource-variable/public-sans";
import "./globals.css";
import { SessionProvider } from "@/lib/session";

const siteUrl = process.env.NEXT_PUBLIC_SITE_URL || "https://orvyn.app";

export const metadata: Metadata = {
  metadataBase: new URL(siteUrl),
  title: { default: "Orvyn: cricket intelligence network", template: "%s | Orvyn" },
  description:
    "A professional profile, performance evidence and discovery platform for emerging cricketers, scouts, coaches, and academies.",
  keywords: [
    "cricket scouting",
    "athlete profile",
    "cricket trials",
    "biomechanics analysis",
    "performance studio",
    "ORVYN",
  ],
  openGraph: {
    type: "website",
    siteName: "ORVYN",
    title: "ORVYN — Talent. Evidence. Opportunity.",
    description:
      "Build your sporting identity, analyze practice footage with Performance Studio, and connect with verified cricket scouts and academies.",
    images: [{ url: "/logo-full.png", width: 1200, height: 630, alt: "ORVYN" }],
  },
  twitter: {
    card: "summary_large_image",
    title: "ORVYN — Talent. Evidence. Opportunity.",
    description:
      "A professional profile, performance evidence and discovery platform for emerging cricketers.",
    images: ["/logo-full.png"],
  },
  icons: {
    icon: [
      { url: "/favicon.ico" },
      { url: "/icon.png", type: "image/png" },
      { url: "/favicon-32x32.png", sizes: "32x32", type: "image/png" },
      { url: "/favicon-16x16.png", sizes: "16x16", type: "image/png" },
    ],
    shortcut: "/favicon.ico",
    apple: "/apple-touch-icon.png",
  },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <SessionProvider>{children}</SessionProvider>
      </body>
    </html>
  );
}
