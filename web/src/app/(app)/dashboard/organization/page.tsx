"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import PageHead from "@/components/PageHead";
import { athletes } from "@/lib/mock";
import { useSession } from "@/lib/session";
import type { ApplicationRecord, Opportunity, OpportunityType, OrganizationProfile, StaffMember } from "@/lib/types";

const TYPES: OpportunityType[] = [
  "Trial",
  "Academy admission",
  "Club recruitment",
  "Tournament",
  "Scholarship",
  "Sponsorship",
];

export default function OrganizationDashboardPage() {
  const { session, ready } = useSession();

  const [orgProfile, setOrgProfile] = useState<OrganizationProfile | null>(null);
  const [listings, setListings] = useState<Opportunity[]>([]);
  const [applications, setApplications] = useState<ApplicationRecord[]>([]);
  const [staffMembers, setStaffMembers] = useState<StaffMember[]>([]);

  // Publish opportunity form state
  const [title, setTitle] = useState("");
  const [type, setType] = useState<OpportunityType>("Trial");
  const [location, setLocation] = useState("India");
  const [deadline, setDeadline] = useState("");
  const [summary, setSummary] = useState("");
  const [pubError, setPubError] = useState("");
  const [pubNotice, setPubNotice] = useState("");
  const [publishing, setPublishing] = useState(false);

  // Staff invitation form state
  const [staffEmail, setStaffEmail] = useState("");
  const [staffRole, setStaffRole] = useState("recruiter");
  const [staffNotice, setStaffNotice] = useState("");
  const [staffError, setStaffError] = useState("");
  const [staffAdding, setStaffAdding] = useState(false);

  // Filter applications by listing
  const [filterListingId, setFilterListingId] = useState<string>("All");

  useEffect(() => {
    if (!ready) return;

    const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    const token = session?.token || (typeof window !== "undefined" ? localStorage.getItem("orvyn.token") : "");
    const headers: Record<string, string> = token ? { Authorization: `Bearer ${token}` } : {};

    // 1. Fetch organization profile
    fetch(`${base}/api/v1/organizations/me`, { headers })
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data) {
          setOrgProfile(data);
          setLocation(data.location || "India");
        }
      })
      .catch(() => {});

    // 2. Fetch opportunities
    fetch(`${base}/api/v1/opportunities`)
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data && Array.isArray(data)) {
          setListings(data);
        }
      })
      .catch(() => {});

    // 3. Fetch applications for this organization
    fetch(`${base}/api/v1/organizations/applications`, { headers })
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data && Array.isArray(data)) {
          setApplications(data);
        }
      })
      .catch(() => {});

    // 4. Fetch staff members
    fetch(`${base}/api/v1/organizations/staff`, { headers })
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data && Array.isArray(data)) {
          setStaffMembers(data);
        }
      })
      .catch(() => {});
  }, [ready, session?.token]);

  // Authentication & Authorization checks
  if (ready && !session) {
    return (
      <div className="panel stack" style={{ maxWidth: 560, margin: "3rem auto", textAlign: "center" }}>
        <h2>Sign-in Required</h2>
        <p className="muted">Please sign in to access the organization hub.</p>
        <div className="row" style={{ justifyContent: "center", marginTop: "1rem" }}>
          <Link className="btn seam" href="/auth">Sign In</Link>
        </div>
      </div>
    );
  }

  if (ready && session && session.role !== "organization" && session.role !== "admin") {
    return (
      <div className="panel stack" style={{ maxWidth: 560, margin: "3rem auto", textAlign: "center" }}>
        <h2>Unauthorized Dashboard Access</h2>
        <p className="muted">
          You are currently signed in as <strong>{session.name}</strong> ({session.role}).
          This dashboard is reserved strictly for organizations.
        </p>
        <div className="row" style={{ justifyContent: "center", marginTop: "1rem" }}>
          <Link
            className="btn seam"
            href={session.role === "athlete" ? "/dashboard/athlete" : "/dashboard/scout"}
          >
            Go to Your {session.role === "athlete" ? "Athlete" : "Scout"} Dashboard
          </Link>
        </div>
      </div>
    );
  }

  const displayName = orgProfile?.name || session?.name || "Organization";

  // Publish Opportunity Handler
  async function handlePublish(e: React.FormEvent) {
    e.preventDefault();
    if (!title.trim() || !deadline.trim()) {
      return setPubError("Please enter a title and a closing deadline date.");
    }
    setPubError("");
    setPublishing(true);

    try {
      const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
      const token = session?.token || (typeof window !== "undefined" ? localStorage.getItem("orvyn.token") : "");
      const headers = {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      };

      const res = await fetch(`${base}/api/v1/opportunities`, {
        method: "POST",
        headers,
        body: JSON.stringify({
          title: title.trim(),
          type,
          organization: displayName,
          location: location || "India",
          deadline,
          ageCategories: ["Under 19", "Under 23"],
          summary: summary.trim() || `Official ${type.toLowerCase()} published by ${displayName}.`,
        }),
      });

      if (res.ok) {
        const newOpp = await res.json();
        setListings([newOpp, ...listings]);
        setTitle("");
        setDeadline("");
        setSummary("");
        setPubNotice(type === "Sponsorship" ? "Submitted for review. Sponsorships go live upon vetting." : "Listing published successfully!");
        setTimeout(() => setPubNotice(""), 4000);
      } else {
        const errJson = await res.json().catch(() => null);
        setPubError(errJson?.detail || "Could not publish opportunity.");
      }
    } catch (err: any) {
      setPubError(err?.message || "Failed to publish listing.");
    } finally {
      setPublishing(false);
    }
  }

  // Update Applicant Status Handler
  async function handleSetStatus(appId: number, listingId: string, slug: string, newStatus: "Shortlisted" | "Declined") {
    const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    const token = session?.token || (typeof window !== "undefined" ? localStorage.getItem("orvyn.token") : "");
    const headers = {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    };

    setApplications((prev) =>
      prev.map((a) => (a.id === appId ? { ...a, status: newStatus } : a))
    );

    try {
      await fetch(`${base}/api/v1/opportunities/${listingId}/applicants/${slug}`, {
        method: "PATCH",
        headers,
        body: JSON.stringify({ status: newStatus }),
      });
    } catch {}
  }

  // Add Staff Member Handler
  async function handleAddStaff(e: React.FormEvent) {
    e.preventDefault();
    if (!staffEmail.trim() || !staffEmail.includes("@")) {
      return setStaffError("Enter a valid user email address.");
    }
    setStaffError("");
    setStaffAdding(true);

    try {
      const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
      const token = session?.token || (typeof window !== "undefined" ? localStorage.getItem("orvyn.token") : "");
      const headers = {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      };

      const res = await fetch(`${base}/api/v1/organizations/staff`, {
        method: "POST",
        headers,
        body: JSON.stringify({
          email: staffEmail.trim(),
          role_in_org: staffRole,
        }),
      });

      if (res.ok) {
        const newMember = await res.json();
        setStaffMembers([...staffMembers, newMember]);
        setStaffEmail("");
        setStaffNotice(`Added ${newMember.email} as ${newMember.role_in_org}.`);
        setTimeout(() => setStaffNotice(""), 4000);
      } else {
        const errJson = await res.json().catch(() => null);
        setStaffError(errJson?.detail || "Could not add staff member.");
      }
    } catch (err: any) {
      setStaffError(err?.message || "Failed to add staff member.");
    } finally {
      setStaffAdding(false);
    }
  }

  // Remove Staff Member Handler
  async function handleRemoveStaff(memberId: number) {
    const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    const token = session?.token || (typeof window !== "undefined" ? localStorage.getItem("orvyn.token") : "");
    const headers: Record<string, string> = token ? { Authorization: `Bearer ${token}` } : {};

    setStaffMembers((prev) => prev.filter((m) => m.id !== memberId));

    try {
      await fetch(`${base}/api/v1/organizations/staff/${memberId}`, {
        method: "DELETE",
        headers,
      });
    } catch {}
  }

  const displayedApps =
    filterListingId === "All"
      ? applications
      : applications.filter((a) => a.listingId === filterListingId);

  return (
    <>
      <PageHead
        title={`Organization Hub: ${displayName}`}
        intro="Manage academy intakes, publish state trials, and review prospective athlete applicants."
      />

      <div className="grid-2" style={{ alignItems: "start" }}>
        <div className="stack">
          {/* 1. Organization Profile Card */}
          <section className="panel" aria-labelledby="org-prof-head">
            <div className="row between">
              <h2 id="org-prof-head">Organization Profile</h2>
              <span className={orgProfile?.verification_status === "Verified" ? "tag" : "tag stump"}>
                {orgProfile?.verification_status ?? "Verified"}
              </span>
            </div>

            <div className="stack" style={{ marginTop: ".75rem" }}>
              <div className="stat-row">
                <div className="stat">
                  <b>{orgProfile?.org_type ?? "Academy"}</b>
                  <span>Organization Type</span>
                </div>
                <div className="stat">
                  <b>{orgProfile?.location ?? "India"}</b>
                  <span>Headquarters</span>
                </div>
                <div className="stat">
                  <b>{staffMembers.length}</b>
                  <span>Staff Members</span>
                </div>
              </div>

              {orgProfile?.contact_person && (
                <div className="small muted">
                  Contact: <strong>{orgProfile.contact_person}</strong> ({orgProfile.contact_email || session?.email})
                </div>
              )}
              {orgProfile?.about && (
                <p className="small muted" style={{ marginTop: ".25rem" }}>
                  {orgProfile.about}
                </p>
              )}
            </div>
          </section>

          {/* 2. Publish Opportunity Form */}
          <section className="panel stack" aria-labelledby="pub-head">
            <h2 id="pub-head">Publish an Opportunity or Trial</h2>
            <p className="muted small">
              Host open trials, academy intakes, or club recruitment sessions.
            </p>

            <form className="stack" onSubmit={handlePublish} noValidate>
              <label className="field">
                <span>Title of Listing</span>
                <input
                  type="text"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="e.g. Under-19 State Squad Open Trials"
                  required
                />
              </label>

              <div className="grid-2">
                <label className="field">
                  <span>Type</span>
                  <select value={type} onChange={(e) => setType(e.target.value as OpportunityType)}>
                    {TYPES.map((t) => (
                      <option key={t}>{t}</option>
                    ))}
                  </select>
                </label>

                <label className="field">
                  <span>Closing Date (YYYY-MM-DD)</span>
                  <input
                    type="text"
                    inputMode="numeric"
                    placeholder="2026-12-15"
                    value={deadline}
                    onChange={(e) => setDeadline(e.target.value)}
                    required
                  />
                </label>
              </div>

              <label className="field">
                <span>Location / Venue</span>
                <input
                  type="text"
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                  placeholder="e.g. Eden Gardens, Kolkata"
                />
              </label>

              <label className="field">
                <span>Summary &amp; Eligibility Requirements</span>
                <textarea
                  rows={3}
                  value={summary}
                  onChange={(e) => setSummary(e.target.value)}
                  placeholder="Describe trial rounds, squad openings, age restrictions, and required gear..."
                />
              </label>

              {pubError && <p role="alert" style={{ color: "var(--seam)", fontWeight: 600 }}>{pubError}</p>}
              {pubNotice && <p role="status" className="small" style={{ color: "var(--stump-lit)", fontWeight: 600 }}>{pubNotice}</p>}

              <button className="btn seam" type="submit" disabled={publishing}>
                {publishing ? "Publishing..." : "Publish Opportunity Listing"}
              </button>
            </form>
          </section>

          {/* 3. Authorized Staff Members Management (Step 7 requirement) */}
          <section className="panel stack" aria-labelledby="staff-head">
            <div className="row between">
              <h2 id="staff-head">Authorized Staff Members</h2>
              <span className="tag plain">{staffMembers.length} Staff</span>
            </div>
            <p className="muted small">
              Manage recruiters and coaches who have authorization to view applications and shortlist candidates.
            </p>

            <div className="stack" style={{ marginTop: ".5rem" }}>
              {staffMembers.map((m) => (
                <div key={m.id} className="row between" style={{ padding: ".5rem 0", borderBottom: "1px solid var(--line)" }}>
                  <div>
                    <strong>{m.name || m.email}</strong>
                    <div className="muted small">{m.email} · Role: {m.role_in_org}</div>
                  </div>
                  {m.role_in_org !== "admin" && (
                    <button
                      type="button"
                      className="btn small secondary"
                      onClick={() => handleRemoveStaff(m.id)}
                      title="Remove staff member"
                    >
                      Remove
                    </button>
                  )}
                </div>
              ))}
            </div>

            <form onSubmit={handleAddStaff} className="stack" style={{ marginTop: "1rem" }}>
              <span className="small" style={{ fontWeight: 600 }}>Invite / Add Staff Member</span>
              <div className="grid-2">
                <input
                  type="email"
                  value={staffEmail}
                  onChange={(e) => setStaffEmail(e.target.value)}
                  placeholder="coach.email@domain.com"
                  required
                />
                <select value={staffRole} onChange={(e) => setStaffRole(e.target.value)}>
                  <option value="recruiter">Recruiter</option>
                  <option value="coach">Coach</option>
                  <option value="staff">Staff</option>
                </select>
              </div>
              {staffError && <p role="alert" style={{ color: "var(--seam)", fontWeight: 600 }}>{staffError}</p>}
              {staffNotice && <p role="status" className="small" style={{ color: "var(--stump-lit)", fontWeight: 600 }}>{staffNotice}</p>}
              <button type="submit" className="btn small secondary" disabled={staffAdding}>
                {staffAdding ? "Adding..." : "Add Staff Member"}
              </button>
            </form>
          </section>
        </div>

        <div className="stack">
          {/* 4. Active Opportunity Listings */}
          <section className="panel" aria-labelledby="listings-head">
            <div className="row between">
              <h2 id="listings-head">Your Published Listings</h2>
              <span className="tag plain">{listings.length} Listings</span>
            </div>
            <div className="stack" style={{ marginTop: ".75rem" }}>
              {listings.map((l) => (
                <div key={l.id} style={{ padding: ".6rem 0", borderBottom: "1px solid var(--line)" }}>
                  <div className="row between">
                    <span className="tag stump">{l.type}</span>
                    <span className="muted small">Closes {l.deadline}</span>
                  </div>
                  <strong style={{ display: "block", marginTop: ".25rem" }}>{l.title}</strong>
                  <div className="muted small">{l.organization} · {l.location}</div>
                  <div className="row between" style={{ marginTop: ".5rem" }}>
                    <span className="small muted">
                      {applications.filter((a) => a.listingId === l.id).length} applicants
                    </span>
                    <button
                      type="button"
                      className="btn small secondary"
                      onClick={() => setFilterListingId(l.id)}
                    >
                      Filter Applicants
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </section>

          {/* 5. Candidate Management & Applications Received */}
          <section className="panel" aria-labelledby="apps-head">
            <div className="row between">
              <h2 id="apps-head">Candidate Applications Received</h2>
              <div className="row" style={{ gap: ".5rem" }}>
                {filterListingId !== "All" && (
                  <button
                    type="button"
                    className="btn small secondary"
                    onClick={() => setFilterListingId("All")}
                  >
                    Clear Filter
                  </button>
                )}
                <span className="tag">{displayedApps.length} Candidates</span>
              </div>
            </div>
            <p className="muted small" style={{ marginTop: ".25rem" }}>
              Review genuine athlete sporting metrics and update evaluation statuses.
            </p>

            {displayedApps.length === 0 ? (
              <div style={{ marginTop: "1rem" }}>
                <p className="muted small">
                  No applications received yet for this listing. Open trials to receive emerging prospects.
                </p>
              </div>
            ) : (
              <div className="table-wrap" style={{ marginTop: ".75rem" }}>
                <table>
                  <thead>
                    <tr>
                      <th>Athlete</th>
                      <th>Listing</th>
                      <th>Status</th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {displayedApps.map((ap) => {
                      const ath = athletes.find((x) => x.slug === ap.slug) || {
                        name: ap.slug.replace("-", " "),
                        role: "Athlete",
                      };

                      return (
                        <tr key={`${ap.id}-${ap.slug}`}>
                          <td>
                            <Link href={`/athletes/${ap.slug}`} style={{ fontWeight: 700 }}>
                              {ath.name}
                            </Link>
                          </td>
                          <td className="small">{ap.opportunity_title || ap.listingId}</td>
                          <td>
                            <span
                              className={
                                ap.status === "Shortlisted"
                                  ? "tag"
                                  : ap.status === "Declined"
                                  ? "tag seam"
                                  : "tag plain"
                              }
                            >
                              {ap.status}
                            </span>
                          </td>
                          <td>
                            <div className="row" style={{ gap: ".4rem", flexWrap: "nowrap" }}>
                              <button
                                type="button"
                                className="btn small"
                                onClick={() => handleSetStatus(ap.id, ap.listingId, ap.slug, "Shortlisted")}
                              >
                                Shortlist
                              </button>
                              <button
                                type="button"
                                className="btn small secondary"
                                onClick={() => handleSetStatus(ap.id, ap.listingId, ap.slug, "Declined")}
                              >
                                Decline
                              </button>
                            </div>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        </div>
      </div>
    </>
  );
}
