"use client";

import { Suspense, useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useSession } from "@/lib/session";
import type { UserRole } from "@/lib/types";
import Logo from "@/components/Logo";

const ROLES: { id: UserRole; label: string }[] = [
  { id: "athlete", label: "Athlete" },
  { id: "scout", label: "Scout / Coach" },
  { id: "organization", label: "Organization" },
];

function AuthForm() {
  const router = useRouter();
  const params = useSearchParams();
  const { signIn } = useSession();
  const [mode, setMode] = useState<"signin" | "signup">(params.get("mode") === "signup" ? "signup" : "signin");
  const [role, setRole] = useState<UserRole>("athlete");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    if (!email.includes("@")) return setError("Enter a valid email address.");
    if (password.length < 8) return setError("Use a password with at least 8 characters.");
    if (mode === "signup" && !name.trim()) return setError("Enter your name.");
    setError("");
    setLoading(true);

    try {
      const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
      const endpoint = mode === "signup" ? `${base}/api/v1/auth/register` : `${base}/api/v1/auth/login`;
      const payload = mode === "signup"
        ? { email, name: name.trim(), role, password }
        : { email, password };

      const res = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      const data = await res.json().catch(() => null);

      if (res.ok && data?.access_token) {
        signIn({
          role: (data.role || role) as UserRole,
          name: data.name || name.trim() || email.split("@")[0],
          token: data.access_token,
          slug: data.slug,
          userId: data.user_id,
          email: email,
        });

        if (mode === "signup") {
          router.push("/onboarding");
        } else {
          router.push("/dashboard");
        }
        return;
      } else {
        if (data?.detail) {
          setError(typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail));
        } else {
          setError(mode === "signup" ? "Could not create account. Please check your inputs." : "Incorrect email or password.");
        }
      }
    } catch {
      setError("Unable to connect to the authentication server. Please ensure the backend is running.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="center-card">
      <Link href="/" className="brand" aria-label="Orvyn home" style={{ textDecoration: "none", marginBottom: "1.5rem", display: "inline-block" }}>
        <Logo variant="light" height={36} priority />
      </Link>
      <h1 style={{ fontSize: "2rem", marginBottom: "1.25rem" }}>
        {mode === "signup" ? "Create your account" : "Sign in to ORVYN"}
      </h1>
      <form className="stack" onSubmit={submit} noValidate>
        {mode === "signup" && (
          <div className="field">
            <span id="role-label">I am registering as an</span>
            <div className="seg" role="group" aria-labelledby="role-label">
              {ROLES.map((r) => (
                <button key={r.id} type="button" aria-pressed={role === r.id} onClick={() => setRole(r.id)}>
                  {r.label}
                </button>
              ))}
            </div>
          </div>
        )}
        {mode === "signup" && (
          <label className="field">
            <span>{role === "organization" ? "Organization name" : "Full name"}</span>
            <input type="text" value={name} onChange={(e) => setName(e.target.value)} autoComplete="name" required />
          </label>
        )}
        <label className="field">
          <span>Email address</span>
          <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="email" required />
        </label>
        <label className="field">
          <span>Password</span>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            autoComplete={mode === "signup" ? "new-password" : "current-password"}
            required
          />
          {mode === "signup" && <small>At least 8 characters.</small>}
        </label>
        {error && (
          <p role="alert" style={{ color: "var(--seam)", fontWeight: 600 }}>
            {error}
          </p>
        )}
        <button className="btn seam" type="submit" disabled={loading}>
          {loading ? "Processing..." : mode === "signup" ? "Create account" : "Sign in"}
        </button>
      </form>
      <p className="muted small" style={{ marginTop: "1rem" }}>
        {mode === "signup" ? "Already have an account? " : "New to Orvyn? "}
        <a
          href="#"
          onClick={(e) => {
            e.preventDefault();
            setMode(mode === "signup" ? "signin" : "signup");
            setError("");
          }}
        >
          {mode === "signup" ? "Sign in" : "Create an account"}
        </a>
      </p>
    </div>
  );
}

export default function AuthPage() {
  return (
    <Suspense>
      <AuthForm />
    </Suspense>
  );
}
