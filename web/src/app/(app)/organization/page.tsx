"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import PageHead from "@/components/PageHead";
import { athletes, opportunities as seedOpps } from "@/lib/mock";
import { useSession } from "@/lib/session";
import type { OpportunityType } from "@/lib/types";

const TYPES: OpportunityType[] = ["Trial", "Academy admission", "Club recruitment", "Tournament", "Scholarship", "Sponsorship"];

interface Applicant {
  slug: string;
  listingId: string;
  status: "New" | "Shortlisted" | "Declined";
}

const seed: Applicant[] = [
  { slug: "aarav-sen", listingId: "op-1", status: "New" },
  { slug: "diya-bose", listingId: "op-1", status: "New" },
  { slug: "tanvi-rao", listingId: "op-7", status: "Shortlisted" },
  { slug: "rohan-gill", listingId: "op-3", status: "New" },
];

export default function OrganizationDashboard() {
  const { session } = useSession();
  const [listings, setListings] = useState(
    seedOpps.slice(0, 3).map((o) => ({ id: o.id, title: o.title, type: o.type, deadline: o.deadline }))
  );
  const [apps, setApps] = useState<Applicant[]>(seed);
  const [title, setTitle] = useState("");
  const [type, setType] = useState<OpportunityType>("Trial");
  const [deadline, setDeadline] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  useEffect(() => {
    const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    // Fetch opportunities
    fetch(`${base}/api/v1/opportunities`)
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data && Array.isArray(data) && data.length > 0) {
          setListings(data.map((o: any) => ({ id: o.id, title: o.title, type: o.type, deadline: o.deadline })));
        }
      })
      .catch(() => {});

    // Fetch applications
    fetch(`${base}/api/v1/opportunities/applications/all`)
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data && Array.isArray(data) && data.length > 0) {
          setApps(data);
        }
      })
      .catch(() => {});
  }, []);

  async function publish(e: React.FormEvent) {
    e.preventDefault();
    if (!title.trim() || !deadline) return setError("Add a title and a closing date.");
    setError("");

    const newId = `op-${Date.now()}`;
    const newListing = { id: newId, title: title.trim(), type, deadline };
    setListings([newListing, ...listings]);
    setNotice(type === "Sponsorship" ? "Submitted. Sponsorships are reviewed by the Orvyn team before they go live." : "Published.");

    try {
      const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
      await fetch(`${base}/api/v1/opportunities`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: title.trim(),
          type,
          organization: session?.name || "Organization",
          location: "India",
          deadline,
          ageCategories: ["Under 19", "Under 23"],
          summary: "Published opportunity on Orvyn platform.",
        }),
      });
    } catch {}

    setTitle("");
    setDeadline("");
  }

  async function setStatus(i: number, status: Applicant["status"]) {
    const target = apps[i];
    setApps((a) => a.map((x, j) => (j === i ? { ...x, status } : x)));

    if (target) {
      try {
        const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
        await fetch(`${base}/api/v1/opportunities/${target.listingId}/applicants/${target.slug}`, {
          method: "PATCH",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ status }),
        });
      } catch {}
    }
  }

  return (
    <>
      <PageHead title="Organization dashboard" intro="Publish listings, review applications and keep a shortlist." />
      <div className="grid-2" style={{ alignItems: "start" }}>
        <section className="panel stack" aria-labelledby="new">
          <h2 id="new">Publish an opportunity</h2>
          <form className="stack" onSubmit={publish} noValidate>
            <label className="field">
              <span>Title</span>
              <input type="text" value={title} onChange={(e) => setTitle(e.target.value)} />
            </label>
            <div className="grid-2">
              <label className="field">
                <span>Type</span>
                <select value={type} onChange={(e) => setType(e.target.value as OpportunityType)}>
                  {TYPES.map((t) => <option key={t}>{t}</option>)}
                </select>
              </label>
              <label className="field">
                <span>Closing date</span>
                <input type="text" inputMode="numeric" placeholder="YYYY-MM-DD" value={deadline} onChange={(e) => setDeadline(e.target.value)} />
              </label>
            </div>
            {error && <p role="alert" style={{ color: "var(--seam)", fontWeight: 600 }}>{error}</p>}
            <button className="btn seam" type="submit">Publish listing</button>
            {notice && <p role="status" className="small">{notice}</p>}
          </form>
        </section>

        <section className="panel" aria-labelledby="mine">
          <h2 id="mine">Your listings</h2>
          <div className="stack">
            {listings.map((l) => (
              <div key={l.id} className="row between">
                <div>
                  <strong>{l.title}</strong>
                  <div className="muted small">{l.type} · closes {l.deadline}</div>
                </div>
                <span className="tag">{apps.filter((a) => a.listingId === l.id).length} applicants</span>
              </div>
            ))}
          </div>
        </section>
      </div>

      <section className="panel" style={{ marginTop: "1.5rem" }} aria-labelledby="apps">
        <h2 id="apps">Applications and shortlist</h2>
        <div className="table-wrap">
          <table>
            <thead>
              <tr><th>Athlete</th><th>Role</th><th>Applied to</th><th className="num">Runs</th><th>Status</th><th><span className="sr-only">Actions</span></th></tr>
            </thead>
            <tbody>
              {apps.map((ap, i) => {
                const a = athletes.find((x) => x.slug === ap.slug) || {
                  name: ap.slug.replace("-", " "),
                  role: "Athlete",
                  stats: { runs: 0 },
                };
                const l = listings.find((x) => x.id === ap.listingId) || seedOpps.find((x) => x.id === ap.listingId) || {
                  title: "Listing",
                };
                return (
                  <tr key={ap.slug + ap.listingId}>
                    <td><Link href={`/athletes/${ap.slug}`} style={{ fontWeight: 700 }}>{a.name}</Link></td>
                    <td>{a.role}</td>
                    <td>{l.title}</td>
                    <td className="num">{a.stats.runs}</td>
                    <td><span className={ap.status === "Shortlisted" ? "tag" : ap.status === "Declined" ? "tag seam" : "tag plain"}>{ap.status}</span></td>
                    <td>
                      <div className="row" style={{ gap: ".4rem", flexWrap: "nowrap" }}>
                        <button className="btn small" onClick={() => setStatus(i, "Shortlisted")}>Shortlist</button>
                        <button className="btn small secondary" onClick={() => setStatus(i, "Declined")}>Decline</button>
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </section>
    </>
  );
}
