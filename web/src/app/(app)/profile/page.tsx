"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import ProfileView from "@/components/ProfileView";
import { useSession } from "@/lib/session";
import { api } from "@/lib/api";
import type { Athlete } from "@/lib/types";

export default function MyProfilePage() {
  const { session, ready } = useSession();
  const [athlete, setAthlete] = useState<Athlete | null>(null);
  const [loading, setLoading] = useState(true);
  const [notFoundState, setNotFoundState] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  useEffect(() => {
    if (!ready) return;

    const token = session?.token || (typeof window !== "undefined" ? localStorage.getItem("orvyn.token") : null);

    if (!token) {
      setLoading(false);
      return;
    }

    let active = true;
    setLoading(true);
    setErrorMsg(null);
    setNotFoundState(false);

    api<Athlete>("/api/v1/athletes/me")
      .then((data) => {
        if (active) {
          setAthlete(data);
          setLoading(false);
        }
      })
      .catch((err: any) => {
        if (active) {
          if (err.message && (err.message.includes("404") || err.message.toLowerCase().includes("not found"))) {
            setNotFoundState(true);
          } else {
            setErrorMsg(err.message || "Failed to load athlete profile.");
          }
          setLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, [ready, session?.token]);

  // Loading state
  if (!ready || loading) {
    return (
      <div className="panel stack" style={{ padding: "3rem 1.5rem", textAlign: "center" }}>
        <p className="muted">Loading athlete profile from ORVYN database...</p>
      </div>
    );
  }

  // Not signed in state
  const token = session?.token || (typeof window !== "undefined" ? localStorage.getItem("orvyn.token") : null);
  if (!token) {
    return (
      <div
        className="panel stack"
        style={{ maxWidth: 540, margin: "3rem auto", textAlign: "center", padding: "2.5rem 1.5rem" }}
      >
        <h2>Sign In to Your Athlete Profile</h2>
        <p className="muted" style={{ marginTop: ".5rem" }}>
          Build your sporting identity, track genuine performance statistics, and connect with scouts and academies.
        </p>
        <div className="row" style={{ justifyContent: "center", marginTop: "1.25rem", gap: "1rem" }}>
          <Link href="/auth" className="btn seam">
            Sign In
          </Link>
          <Link href="/auth?tab=register" className="btn secondary">
            Create Account
          </Link>
        </div>
      </div>
    );
  }

  // No athlete profile associated with this account yet (e.g. newly registered user who hasn't onboarded)
  if (notFoundState) {
    return (
      <div
        className="panel stack"
        style={{ maxWidth: 560, margin: "3rem auto", textAlign: "center", padding: "2.5rem 1.5rem" }}
      >
        <h2>Build Your Athlete Profile</h2>
        <p className="muted" style={{ marginTop: ".5rem" }}>
          You have not set up your athlete profile yet. Take 2 minutes to create your cricketing profile, add your playing role, and showcase your achievements.
        </p>
        <div className="row" style={{ justifyContent: "center", marginTop: "1.25rem" }}>
          <Link href="/onboarding" className="btn seam">
            Start Profile Setup
          </Link>
        </div>
      </div>
    );
  }

  // Generic error
  if (errorMsg || !athlete) {
    return (
      <div
        className="panel stack"
        style={{ maxWidth: 540, margin: "3rem auto", textAlign: "center", padding: "2.5rem 1.5rem" }}
      >
        <h2>Unable to Load Profile</h2>
        <p className="muted" style={{ marginTop: ".5rem" }}>
          {errorMsg || "An unexpected error occurred while loading your profile."}
        </p>
        <div className="row" style={{ justifyContent: "center", marginTop: "1.25rem" }}>
          <button
            type="button"
            className="btn seam"
            onClick={() => window.location.reload()}
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  return <ProfileView athlete={athlete} own={true} onAthleteUpdate={(updated) => setAthlete(updated)} />;
}
