"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { activeSport } from "@/lib/cricket";
import { useSession } from "@/lib/session";
import type { AgeCategory, PlayingLevel, UserRole } from "@/lib/types";
import Logo from "@/components/Logo";

const AGE_CATS: AgeCategory[] = ["Under 14", "Under 16", "Under 19", "Under 23", "Senior"];
const LEVELS: PlayingLevel[] = ["School", "Club", "District", "State", "Academy", "Professional"];
const SCOUT_DESIGNATIONS = ["Head Scout", "Talent Scout", "Bowling Coach", "Batting Coach", "Head Coach", "Academy Director", "Performance Analyst"];
const ORG_TYPES = ["Academy", "Club", "State Association", "School / University", "Tournament Organizer", "Sponsor"];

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

export default function OnboardingPage() {
  const router = useRouter();
  const { session, ready, refreshSession } = useSession();

  const userRole: UserRole = session?.role ?? "athlete";
  const [role, setRole] = useState<UserRole>(userRole);

  useEffect(() => {
    if (session?.role) {
      setRole(session.role);
    }
  }, [session?.role]);

  // Athlete form state
  const [athStep, setAthStep] = useState(0);
  const [athForm, setAthForm] = useState({
    sport: "Cricket",
    age: "18",
    location: "Kolkata, West Bengal",
    ageCategory: "Under 19",
    role: "Batter",
    battingStyle: "Right-hand bat",
    bowlingStyle: "Does not bowl",
    level: "Club",
    team: "",
    tournaments: "",
  });

  // Scout form state
  const [scoutForm, setScoutForm] = useState({
    designation: "Talent Scout",
    organization: "",
    sportsCovered: "Cricket",
    location: "Mumbai, Maharashtra",
    experienceYears: "5",
    accreditations: "BCCI Level 2 Coach",
    bio: "",
  });

  // Organization form state
  const [orgForm, setOrgForm] = useState({
    name: session?.name ?? "",
    orgType: "Academy",
    sportsSupported: "Cricket",
    location: "Bengaluru, Karnataka",
    contactPerson: session?.name ?? "",
    contactEmail: session?.email ?? "",
    contactPhone: "+91 ",
    website: "",
    verificationStatus: "Pending Verification",
    about: "",
  });

  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const batting = activeSport.styleGroups.find((g) => g.key === "battingStyle")!;
  const bowling = activeSport.styleGroups.find((g) => g.key === "bowlingStyle")!;

  // 1. Submit Athlete Onboarding
  async function submitAthlete() {
    if (athStep === 0 && (!athForm.age || !athForm.location.trim() || !athForm.ageCategory)) {
      return setError("Add your age, location and age category to continue.");
    }
    if (athStep === 1 && (!athForm.role || !athForm.battingStyle || !athForm.bowlingStyle)) {
      return setError("Choose your role, batting style and bowling style to continue.");
    }
    setError("");

    if (athStep < 2) {
      setAthStep(athStep + 1);
      return;
    }

    setLoading(true);
    try {
      const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
      const token = session?.token || (typeof window !== "undefined" ? localStorage.getItem("orvyn.token") : "");
      const headers = {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      };

      const payload = {
        primarySport: athForm.sport,
        role: athForm.role,
        level: athForm.level || "Club",
        location: athForm.location,
        age: Number(athForm.age) || 18,
        ageCategory: athForm.ageCategory,
        battingStyle: athForm.battingStyle,
        bowlingStyle: athForm.bowlingStyle,
        currentTeam: athForm.team || undefined,
        teams: athForm.team ? [athForm.team] : [],
        tournaments: athForm.tournaments ? athForm.tournaments.split(",").map((t) => t.trim()) : [],
      };

      await fetch(`${base}/api/v1/athletes/me`, {
        method: "PUT",
        headers,
        body: JSON.stringify(payload),
      });

      await refreshSession();
      router.push("/dashboard/athlete");
    } catch (err: any) {
      setError(err?.message || "Failed to save athlete profile.");
    } finally {
      setLoading(false);
    }
  }

  // 2. Submit Scout / Coach Onboarding
  async function submitScout(e: React.FormEvent) {
    e.preventDefault();
    if (!scoutForm.designation.trim()) return setError("Please enter your professional designation.");
    if (!scoutForm.location.trim()) return setError("Please enter your base location.");
    setError("");
    setLoading(true);

    try {
      const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
      const token = session?.token || (typeof window !== "undefined" ? localStorage.getItem("orvyn.token") : "");
      const headers = {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      };

      const payload = {
        designation: scoutForm.designation,
        organization: scoutForm.organization || "Independent",
        sports_covered: scoutForm.sportsCovered.split(",").map((s) => s.trim()),
        location: scoutForm.location,
        experience_years: Number(scoutForm.experienceYears) || 0,
        accreditations: scoutForm.accreditations,
        bio: scoutForm.bio,
      };

      const res = await fetch(`${base}/api/v1/scouts/me`, {
        method: "PUT",
        headers,
        body: JSON.stringify(payload),
      });

      if (!res.ok) {
        const errJson = await res.json().catch(() => null);
        throw new Error(errJson?.detail || "Failed to update scout profile.");
      }

      await refreshSession();
      router.push("/dashboard/scout");
    } catch (err: any) {
      setError(err?.message || "Error saving scout profile.");
    } finally {
      setLoading(false);
    }
  }

  // 3. Submit Organization Onboarding
  async function submitOrg(e: React.FormEvent) {
    e.preventDefault();
    if (!orgForm.name.trim()) return setError("Please enter your organization name.");
    if (!orgForm.location.trim()) return setError("Please enter your organization location.");
    setError("");
    setLoading(true);

    try {
      const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
      const token = session?.token || (typeof window !== "undefined" ? localStorage.getItem("orvyn.token") : "");
      const headers = {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      };

      const payload = {
        name: orgForm.name,
        org_type: orgForm.orgType,
        sports_supported: orgForm.sportsSupported.split(",").map((s) => s.trim()),
        location: orgForm.location,
        contact_person: orgForm.contactPerson,
        contact_email: orgForm.contactEmail,
        contact_phone: orgForm.contactPhone,
        website: orgForm.website,
        about: orgForm.about,
      };

      const res = await fetch(`${base}/api/v1/organizations/me`, {
        method: "PUT",
        headers,
        body: JSON.stringify(payload),
      });

      if (!res.ok) {
        const errJson = await res.json().catch(() => null);
        throw new Error(errJson?.detail || "Failed to update organization profile.");
      }

      await refreshSession();
      router.push("/dashboard/organization");
    } catch (err: any) {
      setError(err?.message || "Error saving organization profile.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="center-card" style={{ maxWidth: 640 }}>
      <Link href="/" className="brand" aria-label="Orvyn home" style={{ textDecoration: "none", marginBottom: "1.25rem", display: "inline-block" }}>
        <Logo variant="light" height={34} priority />
      </Link>

      <div className="row between" style={{ alignItems: "baseline", marginBottom: "1rem" }}>
        <div>
          <h1 style={{ fontSize: "1.85rem", marginBottom: ".25rem" }}>
            {role === "scout" || role === "coach"
              ? "Scout & Coach Onboarding"
              : role === "organization"
              ? "Organization Profile Setup"
              : "Athlete Sporting Profile"}
          </h1>
          <p className="muted small">
            {role === "scout" || role === "coach"
              ? "Define your scouting radar, club affiliation, and talent criteria."
              : role === "organization"
              ? "Establish your sporting body, academy programs, and trials hub."
              : `Step ${athStep + 1} of 3. Build your evidence-backed sporting presence.`}
          </p>
        </div>
        <span className="tag">{role.toUpperCase()}</span>
      </div>

      {/* Role Switcher if user wants to change perspective */}
      <div className="field" style={{ marginBottom: "1.5rem" }}>
        <div className="seg" role="group" aria-label="Onboarding Role">
          <button type="button" aria-pressed={role === "athlete"} onClick={() => { setRole("athlete"); setError(""); }}>
            Athlete
          </button>
          <button type="button" aria-pressed={role === "scout" || role === "coach"} onClick={() => { setRole("scout"); setError(""); }}>
            Scout / Coach
          </button>
          <button type="button" aria-pressed={role === "organization"} onClick={() => { setRole("organization"); setError(""); }}>
            Organization
          </button>
        </div>
      </div>

      {/* ---------------- ATHLETE ONBOARDING ---------------- */}
      {role === "athlete" && (
        <div className="stack-lg">
          <div className="steps" aria-hidden="true">
            {[0, 1, 2].map((i) => (
              <i key={i} className={i <= athStep ? "done" : ""} />
            ))}
          </div>

          {athStep === 0 && (
            <>
              <div className="grid-2">
                <label className="field">
                  <span>Age</span>
                  <input
                    type="number"
                    min={8}
                    max={60}
                    value={athForm.age}
                    onChange={(e) => setAthForm({ ...athForm, age: e.target.value })}
                  />
                </label>
                <label className="field">
                  <span>Sport</span>
                  <input
                    type="text"
                    value={athForm.sport}
                    onChange={(e) => setAthForm({ ...athForm, sport: e.target.value })}
                  />
                </label>
              </div>
              <label className="field">
                <span>Location</span>
                <input
                  type="text"
                  value={athForm.location}
                  onChange={(e) => setAthForm({ ...athForm, location: e.target.value })}
                  placeholder="City, State"
                />
              </label>
              <Chips
                label="Age category"
                options={AGE_CATS}
                value={athForm.ageCategory}
                onChange={(v) => setAthForm({ ...athForm, ageCategory: v })}
              />
            </>
          )}

          {athStep === 1 && (
            <>
              <Chips
                label="Primary playing role"
                options={activeSport.roles}
                value={athForm.role}
                onChange={(v) => setAthForm({ ...athForm, role: v })}
              />
              <Chips
                label={batting.label}
                options={batting.options}
                value={athForm.battingStyle}
                onChange={(v) => setAthForm({ ...athForm, battingStyle: v })}
              />
              <Chips
                label={bowling.label}
                options={bowling.options}
                value={athForm.bowlingStyle}
                onChange={(v) => setAthForm({ ...athForm, bowlingStyle: v })}
              />
            </>
          )}

          {athStep === 2 && (
            <>
              <Chips
                label="Current playing level"
                options={LEVELS}
                value={athForm.level}
                onChange={(v) => setAthForm({ ...athForm, level: v })}
              />
              <label className="field">
                <span>Current club or academy</span>
                <input
                  type="text"
                  value={athForm.team}
                  onChange={(e) => setAthForm({ ...athForm, team: e.target.value })}
                  placeholder="e.g. Maidan Strikers CC"
                />
              </label>
              <label className="field">
                <span>Key tournaments played</span>
                <input
                  type="text"
                  value={athForm.tournaments}
                  onChange={(e) => setAthForm({ ...athForm, tournaments: e.target.value })}
                  placeholder="e.g. Bengal U19 Trophy, Kanga League (comma separated)"
                />
              </label>
            </>
          )}

          {error && (
            <p role="alert" style={{ color: "var(--seam)", fontWeight: 600 }}>
              {error}
            </p>
          )}

          <div className="row">
            {athStep > 0 && (
              <button className="btn secondary" type="button" onClick={() => setAthStep(athStep - 1)}>
                Back
              </button>
            )}
            <button className="btn seam" type="button" onClick={submitAthlete} disabled={loading}>
              {loading ? "Saving..." : athStep === 2 ? "Complete Setup & View Dashboard" : "Continue"}
            </button>
          </div>
        </div>
      )}

      {/* ---------------- SCOUT / COACH ONBOARDING ---------------- */}
      {(role === "scout" || role === "coach") && (
        <form className="stack-lg" onSubmit={submitScout} noValidate>
          <Chips
            label="Professional designation"
            options={SCOUT_DESIGNATIONS}
            value={scoutForm.designation}
            onChange={(v) => setScoutForm({ ...scoutForm, designation: v })}
          />

          <div className="grid-2">
            <label className="field">
              <span>Organization or Club</span>
              <input
                type="text"
                value={scoutForm.organization}
                onChange={(e) => setScoutForm({ ...scoutForm, organization: e.target.value })}
                placeholder="e.g. Eden Valley Academy or Independent"
                required
              />
            </label>
            <label className="field">
              <span>Base Location</span>
              <input
                type="text"
                value={scoutForm.location}
                onChange={(e) => setScoutForm({ ...scoutForm, location: e.target.value })}
                placeholder="City, State"
                required
              />
            </label>
          </div>

          <div className="grid-2">
            <label className="field">
              <span>Sports Covered</span>
              <input
                type="text"
                value={scoutForm.sportsCovered}
                onChange={(e) => setScoutForm({ ...scoutForm, sportsCovered: e.target.value })}
                placeholder="Cricket"
              />
            </label>
            <label className="field">
              <span>Years of Scouting Experience</span>
              <input
                type="number"
                min={0}
                max={50}
                value={scoutForm.experienceYears}
                onChange={(e) => setScoutForm({ ...scoutForm, experienceYears: e.target.value })}
              />
            </label>
          </div>

          <label className="field">
            <span>Accreditations &amp; Certifications</span>
            <input
              type="text"
              value={scoutForm.accreditations}
              onChange={(e) => setScoutForm({ ...scoutForm, accreditations: e.target.value })}
              placeholder="e.g. BCCI Level 2 Coach, ECB Certified Talent ID"
            />
          </label>

          <label className="field">
            <span>Professional Information / Scouting Focus</span>
            <textarea
              rows={3}
              value={scoutForm.bio}
              onChange={(e) => setScoutForm({ ...scoutForm, bio: e.target.value })}
              placeholder="Age categories tracked, scouting regions, specific player attributes you evaluate..."
            />
          </label>

          {error && (
            <p role="alert" style={{ color: "var(--seam)", fontWeight: 600 }}>
              {error}
            </p>
          )}

          <button className="btn seam" type="submit" disabled={loading}>
            {loading ? "Saving Profile..." : "Complete Scout Setup & Go to Radar"}
          </button>
        </form>
      )}

      {/* ---------------- ORGANIZATION ONBOARDING ---------------- */}
      {role === "organization" && (
        <form className="stack-lg" onSubmit={submitOrg} noValidate>
          <label className="field">
            <span>Organization Name</span>
            <input
              type="text"
              value={orgForm.name}
              onChange={(e) => setOrgForm({ ...orgForm, name: e.target.value })}
              placeholder="e.g. Bengal Cricket Association or Eden Valley Academy"
              required
            />
          </label>

          <Chips
            label="Organization Type"
            options={ORG_TYPES}
            value={orgForm.orgType}
            onChange={(v) => setOrgForm({ ...orgForm, orgType: v })}
          />

          <div className="grid-2">
            <label className="field">
              <span>Sports Supported</span>
              <input
                type="text"
                value={orgForm.sportsSupported}
                onChange={(e) => setOrgForm({ ...orgForm, sportsSupported: e.target.value })}
                placeholder="Cricket"
              />
            </label>
            <label className="field">
              <span>Location (Headquarters)</span>
              <input
                type="text"
                value={orgForm.location}
                onChange={(e) => setOrgForm({ ...orgForm, location: e.target.value })}
                placeholder="City, State"
                required
              />
            </label>
          </div>

          <div className="grid-2">
            <label className="field">
              <span>Primary Contact Person</span>
              <input
                type="text"
                value={orgForm.contactPerson}
                onChange={(e) => setOrgForm({ ...orgForm, contactPerson: e.target.value })}
                placeholder="Full Name"
              />
            </label>
            <label className="field">
              <span>Contact Phone</span>
              <input
                type="tel"
                value={orgForm.contactPhone}
                onChange={(e) => setOrgForm({ ...orgForm, contactPhone: e.target.value })}
                placeholder="+91 ..."
              />
            </label>
          </div>

          <div className="grid-2">
            <label className="field">
              <span>Official Email</span>
              <input
                type="email"
                value={orgForm.contactEmail}
                onChange={(e) => setOrgForm({ ...orgForm, contactEmail: e.target.value })}
              />
            </label>
            <label className="field">
              <span>Official Website</span>
              <input
                type="url"
                value={orgForm.website}
                onChange={(e) => setOrgForm({ ...orgForm, website: e.target.value })}
                placeholder="https://..."
              />
            </label>
          </div>

          <div className="field">
            <span>Verification Status</span>
            <div className="row" style={{ gap: ".5rem", alignItems: "center" }}>
              <span className="tag stump">Pending Verification</span>
              <span className="muted small">New organization registrations undergo standard verification.</span>
            </div>
          </div>

          <label className="field">
            <span>About the Organization</span>
            <textarea
              rows={3}
              value={orgForm.about}
              onChange={(e) => setOrgForm({ ...orgForm, about: e.target.value })}
              placeholder="Describe your academy facilities, squad history, trials calendar..."
            />
          </label>

          {error && (
            <p role="alert" style={{ color: "var(--seam)", fontWeight: 600 }}>
              {error}
            </p>
          )}

          <button className="btn seam" type="submit" disabled={loading}>
            {loading ? "Saving Organization..." : "Complete Organization Setup & Open Hub"}
          </button>
        </form>
      )}
    </div>
  );
}
