"use client";

import { useEffect, useState, use } from "react";
import Link from "next/link";
import ProfileView from "@/components/ProfileView";
import { api } from "@/lib/api";
import type { Athlete } from "@/lib/types";

interface PublicProfileProps {
  params: Promise<{ slug: string }>;
}

export default function PublicProfile({ params }: PublicProfileProps) {
  const { slug } = use(params);
  const [athlete, setAthlete] = useState<Athlete | null>(null);
  const [loading, setLoading] = useState(true);
  const [is404, setIs404] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setIs404(false);
    setErrorMsg(null);

    api<Athlete>(`/api/v1/athletes/${slug}`)
      .then((data) => {
        if (active) {
          setAthlete(data);
          setLoading(false);
        }
      })
      .catch((err: any) => {
        if (active) {
          if (
            err.message &&
            (err.message.includes("404") ||
              err.message.includes("403") ||
              err.message.toLowerCase().includes("not found"))
          ) {
            setIs404(true);
          } else {
            setErrorMsg(err.message || "Failed to load athlete profile.");
          }
          setLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, [slug]);

  if (is404) {
    return (
      <div
        className="panel stack"
        style={{ maxWidth: 540, margin: "3rem auto", textAlign: "center", padding: "2.5rem 1.5rem" }}
      >
        <h2>Athlete Profile Not Found</h2>
        <p className="muted" style={{ marginTop: ".5rem" }}>
          No public athlete profile exists at &ldquo;@{slug}&rdquo;. It may have been removed or set to private.
        </p>
        <div className="row" style={{ justifyContent: "center", marginTop: "1.25rem" }}>
          <Link href="/discover" className="btn seam">
            Discover Athletes
          </Link>
        </div>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="panel stack" style={{ padding: "3rem 1.5rem", textAlign: "center" }}>
        <p className="muted">Loading athlete profile...</p>
      </div>
    );
  }

  if (errorMsg || !athlete) {
    return (
      <div
        className="panel stack"
        style={{ maxWidth: 540, margin: "3rem auto", textAlign: "center", padding: "2.5rem 1.5rem" }}
      >
        <h2>Athlete Profile Unavailable</h2>
        <p className="muted" style={{ marginTop: ".5rem" }}>
          {errorMsg || "We were unable to find or load this athlete profile."}
        </p>
      </div>
    );
  }

  return (
    <ProfileView
      athlete={athlete}
      own={athlete.isOwner}
      onAthleteUpdate={(updated) => setAthlete(updated)}
    />
  );
}
