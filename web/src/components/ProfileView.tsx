"use client";

import { useState } from "react";
import Link from "next/link";
import Avatar from "./Avatar";
import { activeSport } from "@/lib/cricket";
import { api, apiBase } from "@/lib/api";
import type { Achievement, Athlete, CareerEntry, AthleteMediaItem, PlayingLevel } from "@/lib/types";

const LEVELS: PlayingLevel[] = [
  "School",
  "Club",
  "District",
  "State",
  "Academy",
  "University",
  "Professional",
  "Other",
];

const FORMATS = ["T20", "ODI", "Test", "Multi-day", "All formats"];

const POSITIONS = [
  "Top order batter (1-3)",
  "Middle order batter (4-6)",
  "Finisher",
  "New ball bowler",
  "First change bowler",
  "Death overs bowler",
  "Wicketkeeper-batter",
  "All-rounder",
];

const GENDERS = ["Male", "Female", "Non-binary", "Prefer not to say"];

const VISIBILITIES = [
  { value: "public", label: "Public (Visible to everyone)" },
  { value: "scouts_only", label: "Scouts Only (Visible to verified scouts & academies)" },
  { value: "private", label: "Private (Visible only to you)" },
];

const ACHIEVEMENT_CATEGORIES = [
  "Tournament participation",
  "Award / Trophy",
  "Match Record",
  "Career Milestone",
  "Certification",
  "Selection / Representative",
];

const MEDIA_CATEGORIES = [
  { value: "match_photo", label: "Match Photograph" },
  { value: "highlight_video", label: "Highlight Video" },
  { value: "training_clip", label: "Training / Net Session" },
  { value: "certificate", label: "Certificate / Document" },
];

interface ProfileViewProps {
  athlete: Athlete;
  own?: boolean;
  onAthleteUpdate?: (updated: Athlete) => void;
}

export default function ProfileView({
  athlete: initialAthlete,
  own = false,
  onAthleteUpdate,
}: ProfileViewProps) {
  const [athlete, setAthlete] = useState<Athlete>(initialAthlete);
  const [statusMessage, setStatusMessage] = useState("");
  const [errorMessage, setErrorMessage] = useState("");
  const [following, setFollowing] = useState(false);
  const [connected, setConnected] = useState(false);
  const [linkCopied, setLinkCopied] = useState(false);

  // Active modal name: null | "basic" | "cricket" | "stats" | "add_career" | "add_ach" | "upload_media" | "avatar"
  const [activeModal, setActiveModal] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // 1. Basic info edit state
  const [editName, setEditName] = useState(athlete.name);
  const [editLocation, setEditLocation] = useState(athlete.location);
  const [editDob, setEditDob] = useState(athlete.dateOfBirth || "");
  const [editGender, setEditGender] = useState(athlete.gender || "");
  const [editBio, setEditBio] = useState(athlete.bio || "");
  const [editLevel, setEditLevel] = useState<PlayingLevel>(athlete.level || "Club");
  const [editTeam, setEditTeam] = useState(athlete.currentTeam || "");
  const [editVisibility, setEditVisibility] = useState(athlete.visibility || "public");
  const [editOpenToOpportunities, setEditOpenToOpportunities] = useState(athlete.openToOpportunities ?? false);
  const [editShowAge, setEditShowAge] = useState(athlete.showAge ?? true);
  const [editShowDob, setEditShowDob] = useState(athlete.showDob ?? false);

  // 2. Cricket sporting identity edit state
  const [editRole, setEditRole] = useState(athlete.role || "Batter");
  const [editBatting, setEditBatting] = useState(athlete.battingStyle || "Right-hand bat");
  const [editBowling, setEditBowling] = useState(athlete.bowlingStyle || "Does not bowl");
  const [editFormat, setEditFormat] = useState(athlete.primaryFormat || "T20");
  const [editExp, setEditExp] = useState(athlete.yearsOfExperience ?? 0);
  const [editPosition, setEditPosition] = useState(athlete.preferredPosition || "");

  // 3. Stats edit state
  const [editMatches, setEditMatches] = useState(athlete.stats?.matches ?? 0);
  const [editRuns, setEditRuns] = useState(athlete.stats?.runs ?? 0);
  const [editBattingAvg, setEditBattingAvg] = useState(athlete.stats?.battingAvg ?? 0);
  const [editStrikeRate, setEditStrikeRate] = useState(athlete.stats?.strikeRate ?? 0);
  const [editHighestScore, setEditHighestScore] = useState(athlete.stats?.highestScore ?? "");
  const [editWickets, setEditWickets] = useState(athlete.stats?.wickets ?? 0);
  const [editBowlingAvg, setEditBowlingAvg] = useState(athlete.stats?.bowlingAvg ?? 0);
  const [editEconomy, setEditEconomy] = useState(athlete.stats?.economy ?? 0);
  const [editBestBowling, setEditBestBowling] = useState(athlete.stats?.bestBowling ?? "");
  const [editCatches, setEditCatches] = useState(athlete.stats?.catches ?? 0);
  const [editStumpings, setEditStumpings] = useState(athlete.stats?.stumpings ?? 0);
  const [editStatsSource, setEditStatsSource] = useState(athlete.stats?.statsSource || "Self-reported");
  const [editStatsVerified, setEditStatsVerified] = useState(athlete.stats?.statsVerified ?? false);

  // 4. Add Career state
  const [careerTeam, setCareerTeam] = useState("");
  const [careerKind, setCareerKind] = useState("Club");
  const [careerRole, setCareerRole] = useState("");
  const [careerFrom, setCareerFrom] = useState(new Date().getFullYear() - 1);
  const [careerTo, setCareerTo] = useState<string>("Present");
  const [careerNote, setCareerNote] = useState("");

  // 5. Add Achievement state
  const [achTitle, setAchTitle] = useState("");
  const [achCategory, setAchCategory] = useState("Tournament participation");
  const [achYear, setAchYear] = useState(new Date().getFullYear());
  const [achIssuer, setAchIssuer] = useState("");
  const [achDescription, setAchDescription] = useState("");
  const [achCertUrl, setAchCertUrl] = useState("");

  // 6. Upload Media state
  const [mediaFile, setMediaFile] = useState<File | null>(null);
  const [mediaCategory, setMediaCategory] = useState("match_photo");
  const [mediaTitle, setMediaTitle] = useState("");
  const [mediaDesc, setMediaDesc] = useState("");
  const [mediaIsPublic, setMediaIsPublic] = useState(true);

  // 7. Avatar file upload state
  const [avatarFile, setAvatarFile] = useState<File | null>(null);

  const battingGroup = activeSport.styleGroups.find((g) => g.key === "battingStyle")!;
  const bowlingGroup = activeSport.styleGroups.find((g) => g.key === "bowlingStyle")!;
  const showBowling = athlete.bowlingStyle !== "Does not bowl";

  function notifySuccess(msg: string) {
    setStatusMessage(msg);
    setErrorMessage("");
    setTimeout(() => setStatusMessage(""), 4000);
  }

  function notifyError(err: string) {
    setErrorMessage(err);
    setStatusMessage("");
  }

  function updateLocalAthlete(updated: Partial<Athlete>) {
    setAthlete((prev) => {
      const next = { ...prev, ...updated };
      if (onAthleteUpdate) onAthleteUpdate(next);
      return next;
    });
  }

  // Upload helper for actual file storage
  async function uploadFile(file: File, folder = "orvyn_media", resourceType = "auto") {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("folder", folder);
    formData.append("resource_type", resourceType);

    return api<{ url: string; resource_type: string }>("/api/v1/media/upload", {
      method: "POST",
      body: formData,
    });
  }

  // Save Basic Info
  async function handleSaveBasic(e: React.FormEvent) {
    e.preventDefault();
    setIsSubmitting(true);
    try {
      const payload = {
        name: editName.trim(),
        location: editLocation.trim(),
        dateOfBirth: editDob || null,
        gender: editGender || null,
        bio: editBio.trim(),
        level: editLevel,
        currentTeam: editTeam.trim() || null,
        visibility: editVisibility,
        openToOpportunities: editOpenToOpportunities,
        showAge: editShowAge,
        showDob: editShowDob,
      };

      const updated = await api<Athlete>("/api/v1/athletes/me", {
        method: "PUT",
        body: JSON.stringify(payload),
      });

      updateLocalAthlete(updated);
      setActiveModal(null);
      notifySuccess("Identity and profile settings updated successfully.");
    } catch (err: any) {
      notifyError(err.message || "Failed to update profile identity.");
    } finally {
      setIsSubmitting(false);
    }
  }

  // Save Sporting Identity
  async function handleSaveSporting(e: React.FormEvent) {
    e.preventDefault();
    setIsSubmitting(true);
    try {
      const payload = {
        role: editRole,
        battingStyle: editBatting,
        bowlingStyle: editBowling,
        primaryFormat: editFormat,
        yearsOfExperience: Number(editExp),
        preferredPosition: editPosition.trim() || null,
      };

      const updated = await api<Athlete>("/api/v1/athletes/me", {
        method: "PUT",
        body: JSON.stringify(payload),
      });

      updateLocalAthlete(updated);
      setActiveModal(null);
      notifySuccess("Sporting identity updated successfully.");
    } catch (err: any) {
      notifyError(err.message || "Failed to update sporting identity.");
    } finally {
      setIsSubmitting(false);
    }
  }

  // Save Statistics
  async function handleSaveStats(e: React.FormEvent) {
    e.preventDefault();
    setIsSubmitting(true);
    try {
      const payload = {
        matches: Number(editMatches),
        runs: Number(editRuns),
        battingAvg: Number(editBattingAvg),
        strikeRate: Number(editStrikeRate),
        highestScore: editHighestScore ? String(editHighestScore).trim() : null,
        wickets: Number(editWickets),
        bowlingAvg: Number(editBowlingAvg),
        economy: Number(editEconomy),
        bestBowling: editBestBowling ? String(editBestBowling).trim() : null,
        catches: Number(editCatches),
        stumpings: Number(editStumpings),
        statsSource: editStatsSource.trim() || "Self-reported",
        statsVerified: Boolean(editStatsVerified),
      };

      const updated = await api<Athlete>("/api/v1/athletes/me/statistics", {
        method: "PUT",
        body: JSON.stringify(payload),
      });

      updateLocalAthlete(updated);
      setActiveModal(null);
      notifySuccess("Performance statistics saved.");
    } catch (err: any) {
      notifyError(err.message || "Failed to save statistics.");
    } finally {
      setIsSubmitting(false);
    }
  }

  // Add Career History Entry
  async function handleAddCareer(e: React.FormEvent) {
    e.preventDefault();
    if (!careerTeam.trim()) return;
    setIsSubmitting(true);
    try {
      const payload = {
        team: careerTeam.trim(),
        kind: careerKind,
        roleInTeam: careerRole.trim() || null,
        from: Number(careerFrom),
        to: careerTo.trim() || "Present",
        note: careerNote.trim() || null,
      };

      const newEntry = await api<CareerEntry>("/api/v1/athletes/me/career", {
        method: "POST",
        body: JSON.stringify(payload),
      });

      updateLocalAthlete({
        career: [...(athlete.career || []), newEntry],
      });

      setCareerTeam("");
      setCareerRole("");
      setCareerNote("");
      setActiveModal(null);
      notifySuccess("Team history entry added.");
    } catch (err: any) {
      notifyError(err.message || "Failed to add career entry.");
    } finally {
      setIsSubmitting(false);
    }
  }

  // Delete Career Entry
  async function handleDeleteCareer(id?: number) {
    if (!id || !confirm("Remove this team history entry?")) return;
    try {
      await api(`/api/v1/athletes/me/career/${id}`, { method: "DELETE" });
      updateLocalAthlete({
        career: (athlete.career || []).filter((c) => c.id !== id),
      });
      notifySuccess("Career entry removed.");
    } catch (err: any) {
      notifyError(err.message || "Failed to remove entry.");
    }
  }

  // Add Achievement
  async function handleAddAchievement(e: React.FormEvent) {
    e.preventDefault();
    if (!achTitle.trim() || !achIssuer.trim()) return;
    setIsSubmitting(true);
    try {
      const payload = {
        title: achTitle.trim(),
        category: achCategory,
        year: Number(achYear),
        issuer: achIssuer.trim(),
        description: achDescription.trim() || null,
        certificateUrl: achCertUrl.trim() || null,
        verified: false,
      };

      const newAch = await api<Achievement>("/api/v1/athletes/me/achievements", {
        method: "POST",
        body: JSON.stringify(payload),
      });

      updateLocalAthlete({
        achievements: [newAch, ...(athlete.achievements || [])],
      });

      setAchTitle("");
      setAchIssuer("");
      setAchDescription("");
      setAchCertUrl("");
      setActiveModal(null);
      notifySuccess("Achievement added.");
    } catch (err: any) {
      notifyError(err.message || "Failed to add achievement.");
    } finally {
      setIsSubmitting(false);
    }
  }

  // Delete Achievement
  async function handleDeleteAchievement(id?: number) {
    if (!id || !confirm("Remove this achievement?")) return;
    try {
      await api(`/api/v1/athletes/me/achievements/${id}`, { method: "DELETE" });
      updateLocalAthlete({
        achievements: (athlete.achievements || []).filter((a) => a.id !== id),
      });
      notifySuccess("Achievement removed.");
    } catch (err: any) {
      notifyError(err.message || "Failed to remove achievement.");
    }
  }

  // Upload Media Item
  async function handleUploadMedia(e: React.FormEvent) {
    e.preventDefault();
    if (!mediaFile) {
      notifyError("Please choose a file to upload.");
      return;
    }
    setIsSubmitting(true);
    try {
      const resourceType = mediaFile.type.startsWith("video/") ? "video" : "image";
      const uploaded = await uploadFile(mediaFile, "orvyn_media", resourceType);

      const payload = {
        mediaType: resourceType === "video" ? "video" : "image",
        category: mediaCategory,
        url: uploaded.url,
        title: mediaTitle.trim() || null,
        description: mediaDesc.trim() || null,
        isPublic: mediaIsPublic,
      };

      const newMedia = await api<AthleteMediaItem>("/api/v1/athletes/me/media", {
        method: "POST",
        body: JSON.stringify(payload),
      });

      updateLocalAthlete({
        media: [newMedia, ...(athlete.media || [])],
      });

      setMediaFile(null);
      setMediaTitle("");
      setMediaDesc("");
      setActiveModal(null);
      notifySuccess("Media highlight uploaded and saved.");
    } catch (err: any) {
      notifyError(err.message || "Failed to upload media.");
    } finally {
      setIsSubmitting(false);
    }
  }

  // Delete Media Item
  async function handleDeleteMedia(id?: number) {
    if (!id || !confirm("Delete this media highlight?")) return;
    try {
      await api(`/api/v1/athletes/me/media/${id}`, { method: "DELETE" });
      updateLocalAthlete({
        media: (athlete.media || []).filter((m) => m.id !== id),
      });
      notifySuccess("Media item deleted.");
    } catch (err: any) {
      notifyError(err.message || "Failed to delete media.");
    }
  }

  // Upload Profile Avatar
  async function handleUploadAvatar(e: React.FormEvent) {
    e.preventDefault();
    if (!avatarFile) return;
    setIsSubmitting(true);
    try {
      const uploaded = await uploadFile(avatarFile, "orvyn_avatars", "image");
      const updated = await api<Athlete>("/api/v1/athletes/me", {
        method: "PUT",
        body: JSON.stringify({ avatarUrl: uploaded.url }),
      });
      updateLocalAthlete(updated);
      setAvatarFile(null);
      setActiveModal(null);
      notifySuccess("Profile photo updated.");
    } catch (err: any) {
      notifyError(err.message || "Failed to update profile photo.");
    } finally {
      setIsSubmitting(false);
    }
  }

  function copyPublicLink() {
    const url = `${window.location.origin}/athletes/${athlete.slug}`;
    navigator.clipboard.writeText(url).then(() => {
      setLinkCopied(true);
      setTimeout(() => setLinkCopied(false), 3000);
    });
  }

  function printDossier() {
    window.print();
  }

  const hasStats =
    (athlete.stats?.matches ?? 0) > 0 ||
    (athlete.stats?.runs ?? 0) > 0 ||
    (athlete.stats?.wickets ?? 0) > 0;

  const completionPct = athlete.completionPercentage ?? 0;

  return (
    <div className="stack-lg">
      {/* Toast notifications */}
      {statusMessage && (
        <div
          className="panel"
          style={{
            background: "var(--outfield-tint)",
            borderColor: "var(--outfield)",
            padding: ".75rem 1rem",
          }}
        >
          <strong style={{ color: "var(--outfield-deep)" }}>{statusMessage}</strong>
        </div>
      )}
      {errorMessage && (
        <div
          className="panel"
          style={{
            background: "var(--seam-tint)",
            borderColor: "var(--seam)",
            padding: ".75rem 1rem",
          }}
        >
          <strong style={{ color: "var(--seam)" }}>{errorMessage}</strong>
        </div>
      )}

      {/* SECTION 1: Profile Header & Basic Identity */}
      <section className="panel stack" aria-labelledby="profile-heading">
        <div className="cv-head">
          <div style={{ position: "relative" }}>
            <Avatar name={athlete.name} src={athlete.avatarUrl} large />
            {own && (
              <button
                type="button"
                className="btn small secondary"
                title="Update profile photo"
                style={{
                  position: "absolute",
                  bottom: -6,
                  right: -6,
                  minHeight: "28px",
                  padding: "0.2rem 0.5rem",
                  fontSize: "0.75rem",
                  background: "var(--paper)",
                }}
                onClick={() => setActiveModal("avatar")}
              >
                Photo
              </button>
            )}
          </div>

          <div className="stack" style={{ gap: ".35rem", flex: 1, minWidth: 260 }}>
            <div className="row" style={{ gap: ".5rem" }}>
              <h1 id="profile-heading" style={{ fontSize: "clamp(1.8rem, 3.2vw, 2.6rem)" }}>
                {athlete.name}
              </h1>
              {athlete.visibility === "private" && (
                <span className="tag seam">Private</span>
              )}
              {athlete.visibility === "scouts_only" && (
                <span className="tag stump">Scouts Only</span>
              )}
              {athlete.openToOpportunities && (
                <span className="tag">Seeking opportunities</span>
              )}
            </div>

            <div className="muted small">
              @{athlete.slug} · {athlete.role} ·{" "}
              {athlete.showAge || own
                ? `${athlete.age || athlete.ageCategory}`
                : athlete.ageCategory}
              {own && !athlete.showAge && " (Age hidden publicly)"} · {athlete.location}
              {athlete.currentTeam ? ` · Current: ${athlete.currentTeam}` : ""}
            </div>

            <div className="row" style={{ gap: ".4rem", marginTop: ".25rem" }}>
              <span className="tag">{athlete.level}</span>
              <span className="tag plain">{athlete.primarySport || "Cricket"}</span>
              <span className="tag plain">{athlete.battingStyle}</span>
              {showBowling && <span className="tag plain">{athlete.bowlingStyle}</span>}
              {athlete.primaryFormat && (
                <span className="tag plain">{athlete.primaryFormat}</span>
              )}
              <span className="tag stump">{athlete.followers} Followers</span>
            </div>
          </div>

          {/* Action buttons */}
          <div className="row" style={{ marginLeft: "auto", alignSelf: "flex-start" }}>
            {own ? (
              <div className="row" style={{ gap: ".5rem" }}>
                <button
                  type="button"
                  className="btn secondary small"
                  onClick={() => {
                    setEditName(athlete.name);
                    setEditLocation(athlete.location);
                    setEditDob(athlete.dateOfBirth || "");
                    setEditGender(athlete.gender || "");
                    setEditBio(athlete.bio || "");
                    setEditLevel(athlete.level || "Club");
                    setEditTeam(athlete.currentTeam || "");
                    setEditVisibility(athlete.visibility || "public");
                    setEditOpenToOpportunities(athlete.openToOpportunities ?? false);
                    setEditShowAge(athlete.showAge ?? true);
                    setEditShowDob(athlete.showDob ?? false);
                    setActiveModal("basic");
                  }}
                >
                  Edit Profile
                </button>
                <button
                  type="button"
                  className="btn secondary small"
                  onClick={copyPublicLink}
                >
                  {linkCopied ? "Link Copied!" : "Share Profile"}
                </button>
                <button type="button" className="btn secondary small" onClick={printDossier}>
                  Print dossier
                </button>
              </div>
            ) : (
              <div className="row" style={{ gap: ".5rem" }}>
                <button
                  type="button"
                  className={following ? "btn seam small" : "btn small"}
                  onClick={() => {
                    const next = !following;
                    setFollowing(next);
                    setAthlete((a) => ({ ...a, followers: a.followers + (next ? 1 : -1) }));
                  }}
                >
                  {following ? "Following" : "Follow"}
                </button>
                <button
                  type="button"
                  className="btn secondary small"
                  onClick={() => setConnected(!connected)}
                >
                  {connected ? "Connected" : "Connect"}
                </button>
                <button
                  type="button"
                  className="btn secondary small"
                  onClick={copyPublicLink}
                >
                  {linkCopied ? "Copied!" : "Share"}
                </button>
                <button type="button" className="btn secondary small" onClick={printDossier}>
                  Print dossier
                </button>
              </div>
            )}
          </div>
        </div>

        {/* Career Bio */}
        <div style={{ marginTop: ".5rem" }}>
          {athlete.bio ? (
            <p style={{ maxWidth: "68ch", color: "var(--ink)" }}>{athlete.bio}</p>
          ) : (
            <div
              style={{
                padding: ".75rem 1rem",
                background: "var(--chalk)",
                borderRadius: "var(--r-sm)",
                border: "1px dashed var(--line)",
              }}
            >
              <p className="muted small">
                No bio or career summary added yet. Introduce your cricketing journey, strengths, and aspirations.
              </p>
              {own && (
                <button
                  type="button"
                  className="btn small secondary"
                  style={{ marginTop: ".5rem" }}
                  onClick={() => setActiveModal("basic")}
                >
                  + Add Career Summary
                </button>
              )}
            </div>
          )}
        </div>

        {/* Date of Birth info if visible */}
        {(athlete.showDob || own) && athlete.dateOfBirth && (
          <div className="small muted">
            Born: {athlete.dateOfBirth}
            {own && !athlete.showDob && " (Hidden from public view)"}
          </div>
        )}

        {/* Profile Completion Bar */}
        {own && (
          <div
            style={{
              marginTop: ".75rem",
              paddingTop: ".75rem",
              borderTop: "1px solid var(--line)",
            }}
          >
            <div className="row between" style={{ marginBottom: ".35rem" }}>
              <span className="small">
                <strong>Profile Completeness:</strong> {completionPct}%
              </span>
              <span className="small muted">
                {completionPct >= 80 ? "High Visibility" : "Add more sections to attract scouts"}
              </span>
            </div>
            <div className="progress">
              <div style={{ width: `${completionPct}%` }} />
            </div>
          </div>
        )}
      </section>

      {/* SECTION 2: Sporting Identity (Cricket) */}
      <section className="panel stack" aria-labelledby="sporting-heading">
        <div className="row between">
          <div>
            <h2 id="sporting-heading">Cricket Sporting Identity</h2>
            <p className="small muted">Player role, style profile, and match specifications</p>
          </div>
          {own && (
            <button
              type="button"
              className="btn small secondary"
              onClick={() => {
                setEditRole(athlete.role || "Batter");
                setEditBatting(athlete.battingStyle || "Right-hand bat");
                setEditBowling(athlete.bowlingStyle || "Does not bowl");
                setEditFormat(athlete.primaryFormat || "T20");
                setEditExp(athlete.yearsOfExperience ?? 0);
                setEditPosition(athlete.preferredPosition || "");
                setActiveModal("cricket");
              }}
            >
              Edit Identity
            </button>
          )}
        </div>

        <div className="grid-3" style={{ marginTop: ".5rem" }}>
          <div className="stat">
            <span>Primary Sport</span>
            <b>{athlete.primarySport || "Cricket"}</b>
          </div>
          <div className="stat">
            <span>Playing Role</span>
            <b>{athlete.role}</b>
          </div>
          <div className="stat">
            <span>Batting Style</span>
            <b>{athlete.battingStyle}</b>
          </div>
          <div className="stat">
            <span>Bowling Style</span>
            <b>{athlete.bowlingStyle}</b>
          </div>
          <div className="stat">
            <span>Primary Format</span>
            <b>{athlete.primaryFormat || "All formats"}</b>
          </div>
          <div className="stat">
            <span>Experience</span>
            <b>{athlete.yearsOfExperience ? `${athlete.yearsOfExperience} yrs` : "N/A"}</b>
          </div>
        </div>

        {athlete.preferredPosition && (
          <div className="small muted" style={{ marginTop: ".25rem" }}>
            <strong>Preferred Position:</strong> {athlete.preferredPosition}
          </div>
        )}
      </section>

      {/* SECTION 3: Performance Statistics */}
      <section className="panel stack" aria-labelledby="stats-heading">
        <div className="row between">
          <div>
            <div className="row" style={{ gap: ".5rem" }}>
              <h2 id="stats-heading">Career Statistics</h2>
              {athlete.stats?.statsVerified ? (
                <span className="tag">Verified Match Data</span>
              ) : (
                <span className="tag plain">Self-Reported</span>
              )}
            </div>
            <p className="small muted">
              Source: {athlete.stats?.statsSource || "Self-reported by athlete"}
            </p>
          </div>
          {own && (
            <button
              type="button"
              className="btn small secondary"
              onClick={() => {
                setEditMatches(athlete.stats?.matches ?? 0);
                setEditRuns(athlete.stats?.runs ?? 0);
                setEditBattingAvg(athlete.stats?.battingAvg ?? 0);
                setEditStrikeRate(athlete.stats?.strikeRate ?? 0);
                setEditHighestScore(athlete.stats?.highestScore ?? "");
                setEditWickets(athlete.stats?.wickets ?? 0);
                setEditBowlingAvg(athlete.stats?.bowlingAvg ?? 0);
                setEditEconomy(athlete.stats?.economy ?? 0);
                setEditBestBowling(athlete.stats?.bestBowling ?? "");
                setEditCatches(athlete.stats?.catches ?? 0);
                setEditStumpings(athlete.stats?.stumpings ?? 0);
                setEditStatsSource(athlete.stats?.statsSource || "Self-reported");
                setEditStatsVerified(athlete.stats?.statsVerified ?? false);
                setActiveModal("stats");
              }}
            >
              {hasStats ? "Edit Statistics" : "+ Add Statistics"}
            </button>
          )}
        </div>

        {hasStats ? (
          <>
            <div className="stat-row">
              <div className="stat">
                <b>{athlete.stats?.matches ?? 0}</b>
                <span>Matches</span>
              </div>
              <div className="stat">
                <b>{athlete.stats?.runs ?? 0}</b>
                <span>Runs</span>
              </div>
              <div className="stat">
                <b>{athlete.stats?.battingAvg ?? 0}</b>
                <span>Batting Avg</span>
              </div>
              <div className="stat">
                <b>{athlete.stats?.strikeRate ?? 0}</b>
                <span>Strike Rate</span>
              </div>
              <div className="stat">
                <b>{athlete.stats?.highestScore || "-"}</b>
                <span>Highest Score</span>
              </div>
              <div className="stat">
                <b>{athlete.stats?.wickets ?? 0}</b>
                <span>Wickets</span>
              </div>
              {showBowling && (
                <>
                  <div className="stat">
                    <b>{athlete.stats?.bowlingAvg ?? 0}</b>
                    <span>Bowling Avg</span>
                  </div>
                  <div className="stat">
                    <b>{athlete.stats?.economy ?? 0}</b>
                    <span>Economy</span>
                  </div>
                  <div className="stat">
                    <b>{athlete.stats?.bestBowling || "-"}</b>
                    <span>Best Figures</span>
                  </div>
                </>
              )}
              <div className="stat">
                <b>{athlete.stats?.catches ?? 0}</b>
                <span>Catches</span>
              </div>
              {athlete.role.toLowerCase().includes("keeper") && (
                <div className="stat">
                  <b>{athlete.stats?.stumpings ?? 0}</b>
                  <span>Stumpings</span>
                </div>
              )}
            </div>
            <p className="small muted" style={{ marginTop: ".5rem" }}>
              Statistics are recorded directly by the player. Official verification badges require verified tournament scoresheets or league scorebook links.
            </p>
          </>
        ) : (
          <div
            style={{
              padding: "1.5rem",
              background: "var(--chalk)",
              borderRadius: "var(--r-sm)",
              border: "1px dashed var(--line)",
              textAlign: "center",
            }}
          >
            <p className="muted">No career match statistics recorded yet.</p>
            <p className="small muted" style={{ marginTop: ".25rem" }}>
              Adding matches, runs, batting average, and bowling figures helps scouts and coaches assess your form.
            </p>
            {own && (
              <button
                type="button"
                className="btn small seam"
                style={{ marginTop: ".75rem" }}
                onClick={() => setActiveModal("stats")}
              >
                + Add Career Statistics
              </button>
            )}
          </div>
        )}
      </section>

      {/* SECTION 4 & 5: Career History & Achievements Side by Side */}
      <div className="grid-2" style={{ alignItems: "start" }}>
        {/* Career Timeline */}
        <section className="panel stack" aria-labelledby="career-heading">
          <div className="row between">
            <div>
              <h2 id="career-heading">Career History</h2>
              <p className="small muted">Clubs, academies, and representative teams</p>
            </div>
            {own && (
              <button
                type="button"
                className="btn small secondary"
                onClick={() => setActiveModal("add_career")}
              >
                + Add Team
              </button>
            )}
          </div>

          {athlete.career && athlete.career.length > 0 ? (
            <ul className="timeline">
              {athlete.career.map((c) => {
                const fromYr = c.from_year ?? c.from;
                const toYr = c.to_year ?? c.to;
                const role = c.role_in_team ?? c.roleInTeam;
                return (
                  <li key={c.id ?? `${c.team}-${fromYr}`}>
                    <div className="row between" style={{ alignItems: "flex-start" }}>
                      <div>
                        <strong>{c.team}</strong>
                        <div className="muted small">
                          {c.kind} {role ? `· ${role}` : ""} · {fromYr} to {toYr}
                        </div>
                        {c.note && <p className="small" style={{ marginTop: ".25rem" }}>{c.note}</p>}
                      </div>
                      {own && c.id && (
                        <button
                          type="button"
                          className="btn small secondary"
                          title="Remove team"
                          style={{
                            minHeight: "28px",
                            padding: "0.15rem 0.5rem",
                            fontSize: "0.75rem",
                          }}
                          onClick={() => handleDeleteCareer(c.id)}
                        >
                          ✕
                        </button>
                      )}
                    </div>
                  </li>
                );
              })}
            </ul>
          ) : (
            <div
              style={{
                padding: "1rem",
                background: "var(--chalk)",
                borderRadius: "var(--r-sm)",
                border: "1px dashed var(--line)",
              }}
            >
              <p className="muted small">No clubs, academies, or teams listed yet.</p>
              {own && (
                <button
                  type="button"
                  className="btn small secondary"
                  style={{ marginTop: ".5rem" }}
                  onClick={() => setActiveModal("add_career")}
                >
                  + Add First Team / Club
                </button>
              )}
            </div>
          )}
        </section>

        {/* Achievements and Credentials */}
        <section className="panel stack" aria-labelledby="ach-heading">
          <div className="row between">
            <div>
              <h2 id="ach-heading">Achievements &amp; Credentials</h2>
              <p className="small muted">Tournaments, awards, milestones, certifications</p>
            </div>
            {own && (
              <button
                type="button"
                className="btn small secondary"
                onClick={() => setActiveModal("add_ach")}
              >
                + Add
              </button>
            )}
          </div>

          {athlete.achievements && athlete.achievements.length > 0 ? (
            <div className="stack" style={{ gap: ".75rem" }}>
              {athlete.achievements.map((x) => {
                const cert = x.certificateUrl ?? x.certificate_url;
                return (
                  <div
                    key={x.id ?? `${x.title}-${x.year}`}
                    style={{
                      padding: ".75rem",
                      background: "var(--chalk)",
                      borderRadius: "var(--r-sm)",
                    }}
                  >
                    <div className="row between" style={{ alignItems: "flex-start" }}>
                      <div>
                        <div className="row" style={{ gap: ".4rem", marginBottom: ".25rem" }}>
                          <span className={x.verified ? "tag" : "tag plain"}>
                            {x.verified ? "Verified" : "Self-reported"}
                          </span>
                          {x.category && <span className="tag plain">{x.category}</span>}
                          <span className="muted small">{x.year}</span>
                        </div>
                        <strong>{x.title}</strong>
                        <div className="muted small">Issued by {x.issuer}</div>
                        {x.description && (
                          <p className="small" style={{ marginTop: ".3rem" }}>
                            {x.description}
                          </p>
                        )}
                        {cert && (
                          <div style={{ marginTop: ".4rem" }}>
                            <a
                              href={cert.startsWith("http") ? cert : `${apiBase}${cert}`}
                              target="_blank"
                              rel="noreferrer"
                              className="small"
                              style={{ color: "var(--outfield-deep)", textDecoration: "underline" }}
                            >
                              View Supporting Document
                            </a>
                          </div>
                        )}
                      </div>
                      {own && x.id && (
                        <button
                          type="button"
                          className="btn small secondary"
                          title="Remove achievement"
                          style={{
                            minHeight: "28px",
                            padding: "0.15rem 0.5rem",
                            fontSize: "0.75rem",
                          }}
                          onClick={() => handleDeleteAchievement(x.id)}
                        >
                          ✕
                        </button>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          ) : (
            <div
              style={{
                padding: "1rem",
                background: "var(--chalk)",
                borderRadius: "var(--r-sm)",
                border: "1px dashed var(--line)",
              }}
            >
              <p className="muted small">No achievements, tournament records, or certificates added yet.</p>
              {own && (
                <button
                  type="button"
                  className="btn small secondary"
                  style={{ marginTop: ".5rem" }}
                  onClick={() => setActiveModal("add_ach")}
                >
                  + Add First Achievement
                </button>
              )}
            </div>
          )}
        </section>
      </div>

      {/* SECTION 6: Media and Video Highlights */}
      <section className="panel stack" aria-labelledby="media-heading">
        <div className="row between">
          <div>
            <h2 id="media-heading">Media &amp; Match Highlights</h2>
            <p className="small muted">Action photographs, technique footage, and match clips</p>
          </div>
          {own && (
            <button
              type="button"
              className="btn small secondary"
              onClick={() => setActiveModal("upload_media")}
            >
              + Upload Media
            </button>
          )}
        </div>

        {athlete.media && athlete.media.length > 0 ? (
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fill, minmax(240px, 1fr))",
              gap: "1rem",
              marginTop: ".5rem",
            }}
          >
            {athlete.media.map((m) => {
              const fullUrl = m.url.startsWith("http")
                ? m.url
                : m.url.startsWith("/media/")
                ? `${apiBase}${m.url}`
                : m.url;
              const isVideo = m.mediaType === "video" || m.url.match(/\.(mp4|webm|mov)$/i);

              return (
                <div
                  key={m.id}
                  style={{
                    background: "var(--chalk)",
                    borderRadius: "var(--r-sm)",
                    overflow: "hidden",
                    border: "1px solid var(--line)",
                    display: "flex",
                    flexDirection: "column",
                  }}
                >
                  <div
                    style={{
                      background: "#000",
                      width: "100%",
                      aspectRatio: "16 / 9",
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",
                      overflow: "hidden",
                    }}
                  >
                    {isVideo ? (
                      <video
                        src={fullUrl}
                        controls
                        playsInline
                        preload="metadata"
                        style={{ width: "100%", height: "100%", objectFit: "cover" }}
                      />
                    ) : (
                      <img
                        src={fullUrl}
                        alt={m.title || "Match highlight"}
                        style={{ width: "100%", height: "100%", objectFit: "cover" }}
                      />
                    )}
                  </div>
                  <div style={{ padding: ".75rem", flex: 1, display: "grid", gap: ".35rem" }}>
                    <div className="row between">
                      <span className="tag plain" style={{ fontSize: "0.75rem" }}>
                        {m.category.replace("_", " ")}
                      </span>
                      {own && (
                        <button
                          type="button"
                          className="btn small secondary"
                          title="Delete media item"
                          style={{
                            minHeight: "24px",
                            padding: "0.1rem 0.4rem",
                            fontSize: "0.7rem",
                          }}
                          onClick={() => handleDeleteMedia(m.id)}
                        >
                          Delete
                        </button>
                      )}
                    </div>
                    {m.title && <strong>{m.title}</strong>}
                    {m.description && <p className="small muted">{m.description}</p>}
                  </div>
                </div>
              );
            })}
          </div>
        ) : (
          <div
            style={{
              padding: "1.5rem",
              background: "var(--chalk)",
              borderRadius: "var(--r-sm)",
              border: "1px dashed var(--line)",
              textAlign: "center",
            }}
          >
            <p className="muted">No media or match highlights uploaded yet.</p>
            <p className="small muted" style={{ marginTop: ".25rem" }}>
              Upload match photos, technique clips, or match footage to demonstrate your skills to scouting teams.
            </p>
            {own && (
              <button
                type="button"
                className="btn small seam"
                style={{ marginTop: ".75rem" }}
                onClick={() => setActiveModal("upload_media")}
              >
                + Upload First Media
              </button>
            )}
          </div>
        )}
      </section>

      {/* SECTION 7: Performance Intelligence */}
      <section className="panel stack" aria-labelledby="studio-heading">
        <div className="row between">
          <div>
            <h2 id="studio-heading">Performance Intelligence</h2>
            <p className="small muted">Biomechanical analysis from computer vision pipeline</p>
          </div>
          <span className="tag plain">No Fabricated Scores</span>
        </div>

        {athlete.analyses && athlete.analyses.length > 0 ? (
          <div className="stack" style={{ gap: "1rem", marginTop: ".5rem" }}>
            {athlete.analyses.map((an) => (
              <div
                key={an.id}
                style={{
                  padding: "1rem",
                  background: "var(--chalk)",
                  borderRadius: "var(--r-sm)",
                  border: "1px solid var(--line)",
                }}
              >
                <div className="row between">
                  <strong>{an.clipName}</strong>
                  <span className="tag">{an.status}</span>
                </div>
                {an.summary && (
                  <div className="grid-3" style={{ marginTop: ".75rem" }}>
                    {Object.entries(an.summary).map(([k, v]) => (
                      <div className="stat" key={k}>
                        <span>{k}</span>
                        <b>{String(v)}</b>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        ) : (
          <div className="honest" style={{ marginTop: ".5rem" }}>
            <h3>No Video Analysis Recorded Yet</h3>
            <p className="small" style={{ marginTop: ".25rem", lineHeight: 1.5 }}>
              ORVYN&apos;s computer vision pipeline evaluates stance consistency, backlift angle, and head stability directly from side-on delivery footage. Unlike platforms that fabricate arbitrary rating scores, every insight on ORVYN is grounded in physical biomechanics.
            </p>
            <div style={{ marginTop: "1rem" }}>
              <Link href="/studio" className="btn small seam">
                Open Performance Studio to Analyze Batting
              </Link>
            </div>
          </div>
        )}
      </section>

      {/* =========================================================================
          INDEPENDENT SECTION MODALS (Clean Accessible Overlays)
          ========================================================================= */}

      {/* Modal 1: Edit Basic Identity & Privacy */}
      {activeModal === "basic" && (
        <div className="modal-backdrop" style={backdropStyle}>
          <div className="panel stack" style={modalPanelStyle}>
            <div className="row between">
              <h3>Edit Basic Identity &amp; Privacy</h3>
              <button
                type="button"
                className="btn small secondary"
                onClick={() => setActiveModal(null)}
              >
                ✕
              </button>
            </div>
            <form className="stack" onSubmit={handleSaveBasic}>
              <div className="grid-2">
                <label className="field">
                  <span>Full Name</span>
                  <input
                    type="text"
                    value={editName}
                    onChange={(e) => setEditName(e.target.value)}
                    required
                  />
                </label>
                <label className="field">
                  <span>Location</span>
                  <input
                    type="text"
                    placeholder="e.g. Kolkata, West Bengal"
                    value={editLocation}
                    onChange={(e) => setEditLocation(e.target.value)}
                    required
                  />
                </label>
              </div>

              <div className="grid-3">
                <label className="field">
                  <span>Playing Level</span>
                  <select
                    value={editLevel}
                    onChange={(e) => setEditLevel(e.target.value as PlayingLevel)}
                  >
                    {LEVELS.map((lvl) => (
                      <option key={lvl} value={lvl}>
                        {lvl}
                      </option>
                    ))}
                  </select>
                </label>

                <label className="field">
                  <span>Current Team / Club</span>
                  <input
                    type="text"
                    placeholder="e.g. Kalighat Club"
                    value={editTeam}
                    onChange={(e) => setEditTeam(e.target.value)}
                  />
                </label>

                <label className="field">
                  <span>Gender (Optional)</span>
                  <select
                    value={editGender}
                    onChange={(e) => setEditGender(e.target.value)}
                  >
                    <option value="">Select gender</option>
                    {GENDERS.map((g) => (
                      <option key={g} value={g}>
                        {g}
                      </option>
                    ))}
                  </select>
                </label>
              </div>

              <div className="grid-2">
                <label className="field">
                  <span>Date of Birth</span>
                  <input
                    type="date"
                    value={editDob}
                    onChange={(e) => setEditDob(e.target.value)}
                  />
                </label>

                <label className="field">
                  <span>Profile Visibility</span>
                  <select
                    value={editVisibility}
                    onChange={(e) => setEditVisibility(e.target.value)}
                  >
                    {VISIBILITIES.map((v) => (
                      <option key={v.value} value={v.value}>
                        {v.label}
                      </option>
                    ))}
                  </select>
                </label>
              </div>

              <div className="stack" style={{ gap: ".5rem", marginTop: ".25rem" }}>
                <label className="row" style={{ gap: ".5rem", cursor: "pointer" }}>
                  <input
                    type="checkbox"
                    checked={editOpenToOpportunities}
                    onChange={(e) => setEditOpenToOpportunities(e.target.checked)}
                  />
                  <span className="small">Let eligible scouting and academy accounts know I&apos;m seeking opportunities</span>
                </label>
                <label className="row" style={{ gap: ".5rem", cursor: "pointer" }}>
                  <input
                    type="checkbox"
                    checked={editShowAge}
                    onChange={(e) => setEditShowAge(e.target.checked)}
                  />
                  <span className="small">Display age publicly on profile</span>
                </label>

                <label className="row" style={{ gap: ".5rem", cursor: "pointer" }}>
                  <input
                    type="checkbox"
                    checked={editShowDob}
                    onChange={(e) => setEditShowDob(e.target.checked)}
                  />
                  <span className="small">Display full date of birth publicly</span>
                </label>
              </div>

              <label className="field">
                <span>Career Summary / Bio</span>
                <textarea
                  value={editBio}
                  onChange={(e) => setEditBio(e.target.value)}
                  placeholder="Introduce your playing style, achievements, and ambitions..."
                  rows={4}
                />
              </label>

              <div className="row" style={{ marginTop: "1rem" }}>
                <button type="submit" className="btn seam" disabled={isSubmitting}>
                  {isSubmitting ? "Saving..." : "Save Identity"}
                </button>
                <button
                  type="button"
                  className="btn secondary"
                  onClick={() => setActiveModal(null)}
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal 2: Edit Sporting Identity */}
      {activeModal === "cricket" && (
        <div className="modal-backdrop" style={backdropStyle}>
          <div className="panel stack" style={modalPanelStyle}>
            <div className="row between">
              <h3>Edit Cricket Sporting Identity</h3>
              <button
                type="button"
                className="btn small secondary"
                onClick={() => setActiveModal(null)}
              >
                ✕
              </button>
            </div>
            <form className="stack" onSubmit={handleSaveSporting}>
              <div className="grid-2">
                <label className="field">
                  <span>Playing Role</span>
                  <select value={editRole} onChange={(e) => setEditRole(e.target.value)}>
                    {activeSport.roles.map((r) => (
                      <option key={r} value={r}>
                        {r}
                      </option>
                    ))}
                  </select>
                </label>

                <label className="field">
                  <span>Primary Format</span>
                  <select value={editFormat} onChange={(e) => setEditFormat(e.target.value)}>
                    {FORMATS.map((f) => (
                      <option key={f} value={f}>
                        {f}
                      </option>
                    ))}
                  </select>
                </label>
              </div>

              <div className="grid-2">
                <label className="field">
                  <span>Batting Style</span>
                  <select
                    value={editBatting}
                    onChange={(e) => setEditBatting(e.target.value)}
                  >
                    {battingGroup.options.map((opt) => (
                      <option key={opt} value={opt}>
                        {opt}
                      </option>
                    ))}
                  </select>
                </label>

                <label className="field">
                  <span>Bowling Style</span>
                  <select
                    value={editBowling}
                    onChange={(e) => setEditBowling(e.target.value)}
                  >
                    {bowlingGroup.options.map((opt) => (
                      <option key={opt} value={opt}>
                        {opt}
                      </option>
                    ))}
                  </select>
                </label>
              </div>

              <div className="grid-2">
                <label className="field">
                  <span>Years of Active Experience</span>
                  <input
                    type="number"
                    min="0"
                    max="50"
                    value={editExp}
                    onChange={(e) => setEditExp(Number(e.target.value))}
                  />
                </label>

                <label className="field">
                  <span>Preferred Position</span>
                  <select
                    value={editPosition}
                    onChange={(e) => setEditPosition(e.target.value)}
                  >
                    <option value="">Select position</option>
                    {POSITIONS.map((p) => (
                      <option key={p} value={p}>
                        {p}
                      </option>
                    ))}
                  </select>
                </label>
              </div>

              <div className="row" style={{ marginTop: "1rem" }}>
                <button type="submit" className="btn seam" disabled={isSubmitting}>
                  {isSubmitting ? "Saving..." : "Save Sporting Profile"}
                </button>
                <button
                  type="button"
                  className="btn secondary"
                  onClick={() => setActiveModal(null)}
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal 3: Edit Statistics */}
      {activeModal === "stats" && (
        <div className="modal-backdrop" style={backdropStyle}>
          <div className="panel stack" style={modalPanelStyle}>
            <div className="row between">
              <h3>Edit Career Statistics</h3>
              <button
                type="button"
                className="btn small secondary"
                onClick={() => setActiveModal(null)}
              >
                ✕
              </button>
            </div>
            <form className="stack" onSubmit={handleSaveStats}>
              <div className="grid-3">
                <label className="field">
                  <span>Matches</span>
                  <input
                    type="number"
                    min="0"
                    value={editMatches}
                    onChange={(e) => setEditMatches(Number(e.target.value))}
                  />
                </label>

                <label className="field">
                  <span>Runs</span>
                  <input
                    type="number"
                    min="0"
                    value={editRuns}
                    onChange={(e) => setEditRuns(Number(e.target.value))}
                  />
                </label>

                <label className="field">
                  <span>Batting Average</span>
                  <input
                    type="number"
                    step="0.01"
                    min="0"
                    value={editBattingAvg}
                    onChange={(e) => setEditBattingAvg(Number(e.target.value))}
                  />
                </label>

                <label className="field">
                  <span>Strike Rate</span>
                  <input
                    type="number"
                    step="0.1"
                    min="0"
                    value={editStrikeRate}
                    onChange={(e) => setEditStrikeRate(Number(e.target.value))}
                  />
                </label>

                <label className="field">
                  <span>Highest Score</span>
                  <input
                    type="text"
                    placeholder="e.g. 104* or 88"
                    value={editHighestScore}
                    onChange={(e) => setEditHighestScore(e.target.value)}
                  />
                </label>

                <label className="field">
                  <span>Wickets</span>
                  <input
                    type="number"
                    min="0"
                    value={editWickets}
                    onChange={(e) => setEditWickets(Number(e.target.value))}
                  />
                </label>

                <label className="field">
                  <span>Bowling Average</span>
                  <input
                    type="number"
                    step="0.01"
                    min="0"
                    value={editBowlingAvg}
                    onChange={(e) => setEditBowlingAvg(Number(e.target.value))}
                  />
                </label>

                <label className="field">
                  <span>Economy Rate</span>
                  <input
                    type="number"
                    step="0.01"
                    min="0"
                    value={editEconomy}
                    onChange={(e) => setEditEconomy(Number(e.target.value))}
                  />
                </label>

                <label className="field">
                  <span>Best Bowling Figures</span>
                  <input
                    type="text"
                    placeholder="e.g. 5/24 or 3/18"
                    value={editBestBowling}
                    onChange={(e) => setEditBestBowling(e.target.value)}
                  />
                </label>

                <label className="field">
                  <span>Catches</span>
                  <input
                    type="number"
                    min="0"
                    value={editCatches}
                    onChange={(e) => setEditCatches(Number(e.target.value))}
                  />
                </label>

                <label className="field">
                  <span>Stumpings</span>
                  <input
                    type="number"
                    min="0"
                    value={editStumpings}
                    onChange={(e) => setEditStumpings(Number(e.target.value))}
                  />
                </label>
              </div>

              <label className="field">
                <span>Source of Statistics</span>
                <input
                  type="text"
                  placeholder="e.g. CAB 1st Division League, CricHeroes, Club scorebook"
                  value={editStatsSource}
                  onChange={(e) => setEditStatsSource(e.target.value)}
                />
              </label>

              <div className="row" style={{ marginTop: "1rem" }}>
                <button type="submit" className="btn seam" disabled={isSubmitting}>
                  {isSubmitting ? "Saving..." : "Save Statistics"}
                </button>
                <button
                  type="button"
                  className="btn secondary"
                  onClick={() => setActiveModal(null)}
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal 4: Add Career Team Entry */}
      {activeModal === "add_career" && (
        <div className="modal-backdrop" style={backdropStyle}>
          <div className="panel stack" style={modalPanelStyle}>
            <div className="row between">
              <h3>Add Team or Academy History</h3>
              <button
                type="button"
                className="btn small secondary"
                onClick={() => setActiveModal(null)}
              >
                ✕
              </button>
            </div>
            <form className="stack" onSubmit={handleAddCareer}>
              <div className="grid-2">
                <label className="field">
                  <span>Team / Club / Academy Name</span>
                  <input
                    type="text"
                    placeholder="e.g. Sporting Union Club"
                    value={careerTeam}
                    onChange={(e) => setCareerTeam(e.target.value)}
                    required
                  />
                </label>

                <label className="field">
                  <span>Organization Type</span>
                  <select
                    value={careerKind}
                    onChange={(e) => setCareerKind(e.target.value)}
                  >
                    <option value="Club">Club</option>
                    <option value="Academy">Academy</option>
                    <option value="School">School</option>
                    <option value="University">University</option>
                    <option value="District">District Team</option>
                    <option value="State">State Team</option>
                    <option value="National">National Team</option>
                  </select>
                </label>
              </div>

              <div className="grid-3">
                <label className="field">
                  <span>Role in Team (Optional)</span>
                  <input
                    type="text"
                    placeholder="e.g. Captain / Opening Bowler"
                    value={careerRole}
                    onChange={(e) => setCareerRole(e.target.value)}
                  />
                </label>

                <label className="field">
                  <span>From Year</span>
                  <input
                    type="number"
                    min="1990"
                    max={new Date().getFullYear()}
                    value={careerFrom}
                    onChange={(e) => setCareerFrom(Number(e.target.value))}
                    required
                  />
                </label>

                <label className="field">
                  <span>To Year</span>
                  <input
                    type="text"
                    placeholder="e.g. 2024 or Present"
                    value={careerTo}
                    onChange={(e) => setCareerTo(e.target.value)}
                    required
                  />
                </label>
              </div>

              <label className="field">
                <span>Notes / Highlights in this team</span>
                <textarea
                  placeholder="Key performances, trophies won, division promotions..."
                  value={careerNote}
                  onChange={(e) => setCareerNote(e.target.value)}
                  rows={2}
                />
              </label>

              <div className="row" style={{ marginTop: "1rem" }}>
                <button type="submit" className="btn seam" disabled={isSubmitting}>
                  {isSubmitting ? "Adding..." : "Add Team Entry"}
                </button>
                <button
                  type="button"
                  className="btn secondary"
                  onClick={() => setActiveModal(null)}
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal 5: Add Achievement */}
      {activeModal === "add_ach" && (
        <div className="modal-backdrop" style={backdropStyle}>
          <div className="panel stack" style={modalPanelStyle}>
            <div className="row between">
              <h3>Add Achievement or Credential</h3>
              <button
                type="button"
                className="btn small secondary"
                onClick={() => setActiveModal(null)}
              >
                ✕
              </button>
            </div>
            <form className="stack" onSubmit={handleAddAchievement}>
              <label className="field">
                <span>Achievement Title</span>
                <input
                  type="text"
                  placeholder="e.g. Player of the Tournament - U19 District Cup"
                  value={achTitle}
                  onChange={(e) => setAchTitle(e.target.value)}
                  required
                />
              </label>

              <div className="grid-3">
                <label className="field">
                  <span>Category</span>
                  <select
                    value={achCategory}
                    onChange={(e) => setAchCategory(e.target.value)}
                  >
                    {ACHIEVEMENT_CATEGORIES.map((c) => (
                      <option key={c} value={c}>
                        {c}
                      </option>
                    ))}
                  </select>
                </label>

                <label className="field">
                  <span>Year</span>
                  <input
                    type="number"
                    min="1990"
                    max={new Date().getFullYear()}
                    value={achYear}
                    onChange={(e) => setAchYear(Number(e.target.value))}
                    required
                  />
                </label>

                <label className="field">
                  <span>Issuing Organization / Body</span>
                  <input
                    type="text"
                    placeholder="e.g. Cricket Association of Bengal"
                    value={achIssuer}
                    onChange={(e) => setAchIssuer(e.target.value)}
                    required
                  />
                </label>
              </div>

              <label className="field">
                <span>Description / Context</span>
                <textarea
                  placeholder="Details of the achievement, tournament stats, or milestone..."
                  value={achDescription}
                  onChange={(e) => setAchDescription(e.target.value)}
                  rows={2}
                />
              </label>

              <label className="field">
                <span>Supporting Document / Certificate URL</span>
                <input
                  type="text"
                  placeholder="https://... or certificate document URL"
                  value={achCertUrl}
                  onChange={(e) => setAchCertUrl(e.target.value)}
                />
              </label>

              <div className="row" style={{ marginTop: "1rem" }}>
                <button type="submit" className="btn seam" disabled={isSubmitting}>
                  {isSubmitting ? "Saving..." : "Save Achievement"}
                </button>
                <button
                  type="button"
                  className="btn secondary"
                  onClick={() => setActiveModal(null)}
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal 6: Upload Media */}
      {activeModal === "upload_media" && (
        <div className="modal-backdrop" style={backdropStyle}>
          <div className="panel stack" style={modalPanelStyle}>
            <div className="row between">
              <h3>Upload Match Media &amp; Highlights</h3>
              <button
                type="button"
                className="btn small secondary"
                onClick={() => setActiveModal(null)}
              >
                ✕
              </button>
            </div>
            <form className="stack" onSubmit={handleUploadMedia}>
              <label className="field">
                <span>Select File (Image or Video)</span>
                <input
                  type="file"
                  accept="image/*,video/*"
                  onChange={(e) => setMediaFile(e.target.files?.[0] || null)}
                  required
                />
                <small>Supports JPG, PNG, WEBP, MP4, MOV, WEBM (up to 50MB)</small>
              </label>

              <div className="grid-2">
                <label className="field">
                  <span>Media Category</span>
                  <select
                    value={mediaCategory}
                    onChange={(e) => setMediaCategory(e.target.value)}
                  >
                    {MEDIA_CATEGORIES.map((c) => (
                      <option key={c.value} value={c.value}>
                        {c.label}
                      </option>
                    ))}
                  </select>
                </label>

                <label className="field">
                  <span>Title (Optional)</span>
                  <input
                    type="text"
                    placeholder="e.g. 5-wicket haul vs Mohun Bagan"
                    value={mediaTitle}
                    onChange={(e) => setMediaTitle(e.target.value)}
                  />
                </label>
              </div>

              <label className="field">
                <span>Caption / Description</span>
                <textarea
                  placeholder="Add details about the match, opponent, technique or situation..."
                  value={mediaDesc}
                  onChange={(e) => setMediaDesc(e.target.value)}
                  rows={2}
                />
              </label>

              <label className="row" style={{ gap: ".5rem", cursor: "pointer" }}>
                <input
                  type="checkbox"
                  checked={mediaIsPublic}
                  onChange={(e) => setMediaIsPublic(e.target.checked)}
                />
                <span className="small">Make this media visible on public profile</span>
              </label>

              <div className="row" style={{ marginTop: "1rem" }}>
                <button type="submit" className="btn seam" disabled={isSubmitting || !mediaFile}>
                  {isSubmitting ? "Uploading file..." : "Upload Highlight"}
                </button>
                <button
                  type="button"
                  className="btn secondary"
                  onClick={() => setActiveModal(null)}
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal 7: Upload Avatar */}
      {activeModal === "avatar" && (
        <div className="modal-backdrop" style={backdropStyle}>
          <div className="panel stack" style={modalPanelStyle}>
            <div className="row between">
              <h3>Update Profile Photograph</h3>
              <button
                type="button"
                className="btn small secondary"
                onClick={() => setActiveModal(null)}
              >
                ✕
              </button>
            </div>
            <form className="stack" onSubmit={handleUploadAvatar}>
              <label className="field">
                <span>Select New Photo</span>
                <input
                  type="file"
                  accept="image/*"
                  onChange={(e) => setAvatarFile(e.target.files?.[0] || null)}
                  required
                />
                <small>Choose a clear headshot or match action photo (JPG, PNG, WEBP)</small>
              </label>

              <div className="row" style={{ marginTop: "1rem" }}>
                <button type="submit" className="btn seam" disabled={isSubmitting || !avatarFile}>
                  {isSubmitting ? "Uploading photo..." : "Save Photo"}
                </button>
                <button
                  type="button"
                  className="btn secondary"
                  onClick={() => setActiveModal(null)}
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

const backdropStyle: React.CSSProperties = {
  position: "fixed",
  inset: 0,
  backgroundColor: "rgba(22, 35, 29, 0.65)",
  backdropFilter: "blur(2px)",
  display: "flex",
  alignItems: "center",
  justifyContent: "center",
  zIndex: 1000,
  padding: "1rem",
};

const modalPanelStyle: React.CSSProperties = {
  width: "100%",
  maxWidth: "680px",
  maxHeight: "90vh",
  overflowY: "auto",
  boxShadow: "0 10px 25px -5px rgba(0, 0, 0, 0.2), 0 8px 10px -6px rgba(0, 0, 0, 0.2)",
};
