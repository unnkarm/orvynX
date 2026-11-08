"use client";

import { useEffect, useState, type FormEvent } from "react";
import Link from "next/link";
import PageHead from "@/components/PageHead";
import Avatar from "@/components/Avatar";
import type { Athlete, Post, PostKind } from "@/lib/types";
import { api, apiBase } from "@/lib/api";
import { useSession } from "@/lib/session";

type Comment = {
  id: string;
  athlete_slug: string;
  athlete_name: string;
  body: string;
  created_at: string;
};

type Activity = {
  id: string;
  summary: string;
  created_at: string;
};

const KINDS: PostKind[] = ["Update", "Match highlight", "Training update", "Milestone"];

export default function Community() {
  const { session } = useSession();
  const [posts, setPosts] = useState<Post[]>([]);
  const [athletes, setAthletes] = useState<Athlete[]>([]);
  const [liked, setLiked] = useState<Set<string>>(new Set());
  const [following, setFollowing] = useState<Set<string>>(new Set());
  const [kind, setKind] = useState<PostKind>("Update");
  const [body, setBody] = useState("");
  const [media, setMedia] = useState<File | null>(null);
  const [comments, setComments] = useState<Record<string, Comment[]>>({});
  const [commentDrafts, setCommentDrafts] = useState<Record<string, string>>({});
  const [openComments, setOpenComments] = useState<Set<string>>(new Set());
  const [activity, setActivity] = useState<Activity[]>([]);
  const [feedMode, setFeedMode] = useState<"all" | "following">("all");
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    setLoading(true);
    Promise.all([
      api<Post[]>(`/api/v1/community/${feedMode === "following" ? "feed" : "posts"}`),
      api<Athlete[]>("/api/v1/athletes/"),
      session?.role === "athlete" ? api<string[]>("/api/v1/community/follows").catch(() => []) : Promise.resolve([]),
      session?.role === "athlete" ? api<string[]>("/api/v1/community/liked-posts").catch(() => []) : Promise.resolve([]),
      session?.slug && session.role === "athlete"
        ? api<Activity[]>(`/api/v1/community/activity?athlete_slug=${encodeURIComponent(session.slug)}`).catch(() => [])
        : Promise.resolve([]),
    ])
      .then(([feed, athleteProfiles, followed, likedPosts, recentActivity]) => {
        if (!active) return;
        setPosts(feed);
        setAthletes(athleteProfiles);
        setFollowing(new Set(followed));
        setLiked(new Set(likedPosts));
        setActivity(recentActivity);
        setError("");
      })
      .catch((err: Error) => {
        if (active) setError(err.message || "Could not load the athlete feed.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => { active = false; };
  }, [session?.role, session?.slug, feedMode]);

  async function publish(e: FormEvent) {
    e.preventDefault();
    if (!session?.token || session.role !== "athlete") {
      setError("Sign in with an athlete account to share an update.");
      return;
    }
    if (!body.trim() && !media) return;
    setBusy(true);
    setError("");
    try {
      let mediaUrl: string | undefined;
      if (media) {
        const formData = new FormData();
        formData.append("file", media);
        const response = await fetch(`${apiBase}/api/v1/community/media`, {
          method: "POST",
          headers: { Authorization: `Bearer ${session.token}` },
          body: formData,
        });
        if (!response.ok) {
          const data = await response.json().catch(() => null);
          throw new Error(data?.detail || "Media upload failed.");
        }
        mediaUrl = (await response.json()).url;
      }
      const newPost = await api<Post>("/api/v1/community/posts", {
        method: "POST",
        body: JSON.stringify({ kind, body: body.trim(), media_url: mediaUrl }),
      });
      setPosts((old) => [newPost, ...old]);
      setBody("");
      setMedia(null);
      setActivity((old) => [{ id: `local-${Date.now()}`, summary: `Shared a ${kind.toLowerCase()}.`, created_at: new Date().toISOString() }, ...old]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not publish the update.");
    } finally {
      setBusy(false);
    }
  }

  async function toggleLike(id: string) {
    if (!session?.token || session.role !== "athlete") {
      setError("Sign in with an athlete account to like posts.");
      return;
    }
    try {
      const result = await api<{ liked: boolean; likes_count: number }>(`/api/v1/community/posts/${id}/like`, { method: "POST" });
      setLiked((old) => {
        const next = new Set(old);
        result.liked ? next.add(id) : next.delete(id);
        return next;
      });
      setPosts((old) => old.map((post) => post.id === id ? { ...post, likes: result.likes_count } : post));
      setError("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not update the like.");
    }
  }

  async function toggleFollow(slug: string) {
    if (!session?.token || session.role !== "athlete") {
      setError("Sign in with an athlete account to follow players.");
      return;
    }
    try {
      const result = await api<{ followed: boolean }>(`/api/v1/community/athletes/${slug}/follow`, { method: "POST" });
      setFollowing((old) => {
        const next = new Set(old);
        result.followed ? next.add(slug) : next.delete(slug);
        return next;
      });
      setError("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not update following.");
    }
  }

  async function toggleComments(postId: string) {
    const opening = !openComments.has(postId);
    setOpenComments((old) => {
      const next = new Set(old);
      opening ? next.add(postId) : next.delete(postId);
      return next;
    });
    if (opening && !comments[postId]) {
      try {
        const result = await api<Comment[]>(`/api/v1/community/posts/${postId}/comments`);
        setComments((old) => ({ ...old, [postId]: result }));
      } catch (err) {
        setError(err instanceof Error ? err.message : "Could not load comments.");
      }
    }
  }

  async function addComment(postId: string) {
    const draft = (commentDrafts[postId] || "").trim();
    if (!draft) return;
    if (!session?.token || session.role !== "athlete") {
      setError("Sign in with an athlete account to comment.");
      return;
    }
    try {
      const comment = await api<Comment>(`/api/v1/community/posts/${postId}/comments`, {
        method: "POST",
        body: JSON.stringify({ body: draft }),
      });
      setComments((old) => ({ ...old, [postId]: [...(old[postId] || []), comment] }));
      setPosts((old) => old.map((post) => post.id === postId ? { ...post, comments: post.comments + 1 } : post));
      setCommentDrafts((old) => ({ ...old, [postId]: "" }));
      setError("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not add comment.");
    }
  }

  const suggestions = athletes.filter((a) => a.slug !== session?.slug).slice(0, 4);
  const canPost = session?.role === "athlete" && Boolean(session.token);

  return (
    <>
      <PageHead title="Community" intro="Share match highlights, training updates and milestones with the players you follow." />
      <div className="split feed">
        <div className="stack">
          <form className="panel stack" onSubmit={publish}>
            <label className="field">
              <span>Share an update</span>
              <textarea value={body} onChange={(e) => setBody(e.target.value)} maxLength={3000} placeholder="What happened in your match or training session?" disabled={!canPost} />
            </label>
            <label className="field">
              <span className="small">Add a match photo or training clip (25MB max)</span>
              <input type="file" accept="image/jpeg,image/png,image/webp,video/mp4,video/quicktime" onChange={(event) => setMedia(event.target.files?.[0] ?? null)} disabled={!canPost} />
              {media && <span className="muted small">{media.name}</span>}
            </label>
            <div className="row between">
              <label className="field" style={{ minWidth: 190 }}>
                <span className="sr-only">Post type</span>
                <select value={kind} onChange={(e) => setKind(e.target.value as PostKind)}>
                  {KINDS.map((k) => <option key={k}>{k}</option>)}
                </select>
              </label>
              <button className="btn" type="submit" disabled={!canPost || (!body.trim() && !media) || busy}>{busy ? "Sharing…" : "Post"}</button>
            </div>
            {!canPost && <p className="muted small">Sign in as an athlete to share updates, like, comment or follow players.</p>}
          </form>

          <div className="row" role="group" aria-label="Choose feed">
            <button type="button" className={feedMode === "all" ? "btn small" : "btn small secondary"} aria-pressed={feedMode === "all"} onClick={() => setFeedMode("all")}>Everyone</button>
            <button type="button" className={feedMode === "following" ? "btn small" : "btn small secondary"} aria-pressed={feedMode === "following"} onClick={() => setFeedMode("following")} disabled={!canPost}>Following</button>
          </div>

          {error && <p className="caveat" role="alert">{error}</p>}
          {loading && <p className="muted" role="status">Loading athlete updates…</p>}
          {!loading && posts.length === 0 && <section className="panel"><h2>No updates yet</h2><p className="muted">Athlete match highlights, training progress and milestones will appear here.</p></section>}
          {posts.map((p) => {
            const a = athletes.find((athlete) => athlete.slug === p.authorSlug) || {
              name: p.authorSlug.replace("-", " "),
              role: "Athlete",
            };
            const on = liked.has(p.id);
            return (
              <article key={p.id} className="panel post">
                <div className="post-head">
                  <Avatar name={a.name} />
                  <div>
                    <Link href={`/athletes/${p.authorSlug}`} style={{ fontWeight: 700 }}>{a.name}</Link>
                    <div className="muted small">{a.role} · {p.when}</div>
                  </div>
                  <span className="tag stump" style={{ marginLeft: "auto" }}>{p.kind}</span>
                </div>
                <p style={{ maxWidth: "66ch" }}>{p.body}</p>
                {p.media_url && (/\.(mp4|mov)(\?|$)/i.test(p.media_url) ? (
                  <video src={p.media_url} controls preload="metadata" style={{ maxWidth: "100%", borderRadius: 8 }} />
                ) : (
                  <img src={p.media_url} alt={`${a.name}'s sporting update`} style={{ maxWidth: "100%", borderRadius: 8 }} />
                ))}
                <div className="post-actions">
                  <button aria-pressed={on} onClick={() => toggleLike(p.id)}>{on ? "Liked" : "Like"} ({p.likes})</button>
                  <button aria-expanded={openComments.has(p.id)} onClick={() => toggleComments(p.id)}>Comment ({p.comments})</button>
                  <button>Share ({p.shares})</button>
                </div>
                {openComments.has(p.id) && (
                  <div className="stack" style={{ marginTop: ".8rem" }}>
                    {(comments[p.id] || []).map((comment) => (
                      <p key={comment.id} className="small"><strong>{comment.athlete_name}</strong> {comment.body}</p>
                    ))}
                    {(comments[p.id] || []).length === 0 && <p className="muted small">No comments yet.</p>}
                    <form className="row" onSubmit={(event) => { event.preventDefault(); void addComment(p.id); }}>
                      <input aria-label="Write a sporting comment" maxLength={1000} value={commentDrafts[p.id] || ""} onChange={(event) => setCommentDrafts((old) => ({ ...old, [p.id]: event.target.value }))} placeholder="Add an encouraging comment…" disabled={!canPost} />
                      <button className="btn small" disabled={!canPost || !(commentDrafts[p.id] || "").trim()}>Send</button>
                    </form>
                  </div>
                )}
              </article>
            );
          })}
        </div>

        <aside className="panel" aria-labelledby="follow" style={{ position: "sticky", top: "1rem" }}>
          <h2 id="follow" style={{ fontSize: "1.2rem" }}>Players to follow</h2>
          <div className="stack">
            {suggestions.map((a) => {
              const f = following.has(a.slug);
              return (
                <div key={a.slug} className="row" style={{ flexWrap: "nowrap" }}>
                  <Avatar name={a.name} />
                  <div style={{ minWidth: 0 }}>
                    <Link href={`/athletes/${a.slug}`} style={{ fontWeight: 700 }}>{a.name}</Link>
                    <div className="muted small">{a.role}, {a.location.split(",")[0]}</div>
                  </div>
                  <button
                    className={f ? "btn small secondary" : "btn small"}
                    style={{ marginLeft: "auto" }}
                    aria-pressed={f}
                    onClick={() => void toggleFollow(a.slug)}
                  >
                    {f ? "Following" : "Follow"}
                  </button>
                </div>
              );
            })}
          </div>
          {activity.length > 0 && (
            <div className="stack" style={{ marginTop: "1.5rem" }}>
              <h3 style={{ fontSize: "1rem" }}>Your recent activity</h3>
              {activity.slice(0, 5).map((item) => <p key={item.id} className="muted small">{item.summary}</p>)}
            </div>
          )}
        </aside>
      </div>
    </>
  );
}
