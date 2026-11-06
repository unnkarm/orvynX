"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { activeSport } from "@/lib/cricket";
import type { AgeCategory, PlayingLevel } from "@/lib/types";
import Logo from "@/components/Logo";

const AGE_CATS: AgeCategory[] = ["Under 14", "Under 16", "Under 19", "Under 23", "Senior"];
const LEVELS: PlayingLevel[] = ["School", "Club", "District", "State", "Academy", "Professional"];

function Chips({
  label,
  options,
  value,
  onChange,
}: {
  label: string;
  options: string[];
  value: string;
  onChange: (v: string) => void;
}) {
  return (
    <div className="field">
      <span id={`l-${label}`}>{label}</span>
      <div className="chips" role="group" aria-labelledby={`l-${label}`}>
        {options.map((o) => (
          <button key={o} type="button" className="chip" aria-pressed={value === o} onClick={() => onChange(o)}>
            {o}
          </button>
        ))}
      </div>
    </div>
  );
}

export default function Onboarding() {
  const router = useRouter();
  const [step, setStep] = useState(0);
  const [error, setError] = useState("");
  const [f, setF] = useState({
    age: "",
    location: "",
    ageCategory: "",
    role: "",
    battingStyle: "",
    bowlingStyle: "",
    level: "",
    team: "",
    tournaments: "",
  });
  const set = (k: keyof typeof f) => (v: string) => setF((p) => ({ ...p, [k]: v }));

  const batting = activeSport.styleGroups.find((g) => g.key === "battingStyle")!;
  const bowling = activeSport.styleGroups.find((g) => g.key === "bowlingStyle")!;

  async function next() {
    if (step === 0 && (!f.age || !f.location.trim() || !f.ageCategory)) {
      return setError("Add your age, location and age category to continue.");
    }
    if (step === 1 && (!f.role || !f.battingStyle || !f.bowlingStyle)) {
      return setError("Choose your role, batting style and bowling style to continue.");
    }
    setError("");
    if (step < 2) {
      setStep(step + 1);
    } else {
      try {
        let athleteName = "New Athlete";
        let token = "";
        try {
          const raw = localStorage.getItem("orvyn.session");
          if (raw) {
            const parsed = JSON.parse(raw);
            athleteName = parsed.name || athleteName;
            token = parsed.token || "";
          }
          if (!token) {
            token = localStorage.getItem("orvyn.token") || "";
          }
        } catch {}

        const slug = athleteName.toLowerCase().replace(/[^a-z0-9]+/g, "-");
        const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
        const authHeaders: Record<string, string> = token ? { Authorization: `Bearer ${token}` } : {};

        const payload = {
          slug,
          name: athleteName,
          age: Number(f.age) || 18,
          ageCategory: f.ageCategory,
          location: f.location,
          role: f.role,
          battingStyle: f.battingStyle,
          bowlingStyle: f.bowlingStyle,
          level: f.level || "Club",
          currentTeam: f.team || undefined,
          teams: f.team ? [f.team] : [],
          tournaments: f.tournaments ? f.tournaments.split(",").map((t) => t.trim()) : [],
        };

        // Try updating existing profile via /me first
        let res = await fetch(`${base}/api/v1/athletes/me`, {
          method: "PUT",
          headers: { "Content-Type": "application/json", ...authHeaders },
          body: JSON.stringify(payload),
        });

        // If not found, create new profile via POST
        if (!res.ok) {
          res = await fetch(`${base}/api/v1/athletes`, {
            method: "POST",
            headers: { "Content-Type": "application/json", ...authHeaders },
            body: JSON.stringify(payload),
          });
        }

        if (res.ok) {
          const savedData = await res.json();
          try {
            const raw = localStorage.getItem("orvyn.session");
            if (raw) {
              const parsed = JSON.parse(raw);
              parsed.slug = savedData.slug;
              localStorage.setItem("orvyn.session", JSON.stringify(parsed));
            }
          } catch {}
        }
      } catch (err) {
        console.warn("Onboarding save warning:", err);
      }
      router.push("/profile");
    }
  }

  return (
    <div className="center-card">
      <Link href="/" className="brand" aria-label="Orvyn home" style={{ textDecoration: "none", marginBottom: "1.5rem", display: "inline-block" }}>
        <Logo variant="light" height={34} priority />
      </Link>
      <h1 style={{ fontSize: "2rem", marginBottom: ".4rem" }}>Set up your {activeSport.name.toLowerCase()} profile</h1>
      <p className="muted" style={{ marginBottom: "1.25rem" }}>
        Step {step + 1} of 3. You can change all of this later.
      </p>
      <div className="steps" aria-hidden="true">
        {[0, 1, 2].map((i) => (
          <i key={i} className={i <= step ? "done" : ""} />
        ))}
      </div>

      <div className="stack-lg">
        {step === 0 && (
          <>
            <label className="field">
              <span>Age</span>
              <input type="number" min={8} max={60} value={f.age} onChange={(e) => set("age")(e.target.value)} />
            </label>
            <label className="field">
              <span>Location</span>
              <input type="text" value={f.location} onChange={(e) => set("location")(e.target.value)} placeholder="City, state" />
            </label>
            <Chips label="Age category" options={AGE_CATS} value={f.ageCategory} onChange={set("ageCategory")} />
          </>
        )}
        {step === 1 && (
          <>
            <Chips label="Primary role" options={activeSport.roles} value={f.role} onChange={set("role")} />
            <Chips label={batting.label} options={batting.options} value={f.battingStyle} onChange={set("battingStyle")} />
            <Chips label={bowling.label} options={bowling.options} value={f.bowlingStyle} onChange={set("bowlingStyle")} />
          </>
        )}
        {step === 2 && (
          <>
            <Chips label="Playing level" options={LEVELS} value={f.level} onChange={set("level")} />
            <label className="field">
              <span>Current team or academy</span>
              <input type="text" value={f.team} onChange={(e) => set("team")(e.target.value)} />
            </label>
            <label className="field">
              <span>Tournaments you have played</span>
              <input type="text" value={f.tournaments} onChange={(e) => set("tournaments")(e.target.value)} />
              <small>Separate with commas. You can add certificates and achievements from your profile.</small>
            </label>
          </>
        )}

        {error && (
          <p role="alert" style={{ color: "var(--seam)", fontWeight: 600 }}>
            {error}
          </p>
        )}
        <div className="row">
          {step > 0 && (
            <button className="btn secondary" type="button" onClick={() => setStep(step - 1)}>
              Back
            </button>
          )}
          <button className="btn seam" type="button" onClick={next}>
            {step === 2 ? "Finish and view profile" : "Continue"}
          </button>
        </div>
      </div>
    </div>
  );
}
