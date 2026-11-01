"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import PageHead from "@/components/PageHead";
import Avatar from "@/components/Avatar";
import { athleteBySlug, athletes, currentAthlete, posts as seed } from "@/lib/mock";
import type { Post, PostKind } from "@/lib/types";

const KINDS: PostKind[] = ["Update", "Match highlight", "Training update", "Milestone"];

export default function Community() {
  const [posts, setPosts] = useState<Post[]>(seed);
  const [liked, setLiked] = useState<Set<string>>(new Set());
  const [following, setFollowing] = useState<Set<string>>(new Set());
  const [kind, setKind] = useState<PostKind>("Update");
  const [body, setBody] = useState("");

  useEffect(() => {
    const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    fetch(`${base}/api/v1/community/posts`)
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data && Array.isArray(data) && data.length > 0) {
          setPosts(data);
        }
      })
      .catch(() => {});
  }, []);

  async function publish(e: React.FormEvent) {
    e.preventDefault();
    if (!body.trim()) return;
    const newPostId = `p-${Date.now()}`;
    const newPost: Post = {
      id: newPostId,
      authorSlug: currentAthlete.slug,
      kind,
      body: body.trim(),
      when: "Just now",
      likes: 0,
      comments: 0,
      shares: 0,
    };
    setPosts([newPost, ...posts]);
    setBody("");

    try {
      const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
      await fetch(`${base}/api/v1/community/posts`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          authorSlug: currentAthlete.slug,
          kind,
          body: newPost.body,
        }),
      });
    } catch {}
  }

  async function toggleLike(id: string) {
    const on = liked.has(id);
    setLiked((s) => {
      const n = new Set(s);
      on ? n.delete(id) : n.add(id);
      return n;
    });
    setPosts((ps) => ps.map((p) => (p.id === id ? { ...p, likes: p.likes + (on ? -1 : 1) } : p)));

    try {
      const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
      await fetch(`${base}/api/v1/community/posts/${id}/like?athlete_slug=${currentAthlete.slug}`, {
        method: "POST",
      });
    } catch {}
  }

  const suggestions = athletes.filter((a) => a.slug !== currentAthlete.slug).slice(0, 4);

  return (
    <>
      <PageHead title="Community" intro="Share match highlights, training updates and milestones with the players you follow." />
      <div className="split feed">
        <div className="stack">
          <form className="panel stack" onSubmit={publish}>
            <label className="field">
              <span>Share an update</span>
              <textarea value={body} onChange={(e) => setBody(e.target.value)} placeholder="What happened in your match or training session?" />
            </label>
            <div className="row between">
              <label className="field" style={{ minWidth: 190 }}>
                <span className="sr-only">Post type</span>
                <select value={kind} onChange={(e) => setKind(e.target.value as PostKind)}>
                  {KINDS.map((k) => <option key={k}>{k}</option>)}
                </select>
              </label>
              <button className="btn" type="submit" disabled={!body.trim()}>Post</button>
            </div>
          </form>

          {posts.map((p) => {
            const a = athleteBySlug(p.authorSlug) || {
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
                <div className="post-actions">
                  <button aria-pressed={on} onClick={() => toggleLike(p.id)}>{on ? "Liked" : "Like"} ({p.likes})</button>
                  <button>Comment ({p.comments})</button>
                  <button>Share ({p.shares})</button>
                </div>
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
                    onClick={() =>
                      setFollowing((s) => {
                        const n = new Set(s);
                        f ? n.delete(a.slug) : n.add(a.slug);
                        return n;
                      })
                    }
                  >
                    {f ? "Following" : "Follow"}
                  </button>
                </div>
              );
            })}
          </div>
        </aside>
      </div>
    </>
  );
}
