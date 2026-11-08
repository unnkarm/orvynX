"use client";

import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from "react";
import type { UserRole } from "./types";

export interface Session {
  role: UserRole;
  name: string;
  token?: string;
  slug?: string;
  userId?: number;
  email?: string;
  onboardingCompleted?: boolean;
}

export interface SessionCtx {
  session: Session | null;
  ready: boolean;
  signIn: (s: Session) => void;
  signOut: () => void;
  refreshSession: () => Promise<void>;
}

const Ctx = createContext<SessionCtx>({
  session: null,
  ready: false,
  signIn: () => {},
  signOut: () => {},
  refreshSession: async () => {},
});

const KEY = "orvyn.session";
const TOKEN_KEY = "orvyn.token";

export function SessionProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<Session | null>(null);
  const [ready, setReady] = useState(false);

  const signOut = useCallback(() => {
    setSession(null);
    try {
      localStorage.removeItem(KEY);
      localStorage.removeItem(TOKEN_KEY);
    } catch {
      /* ignore */
    }
  }, []);

  const signIn = useCallback((s: Session) => {
    setSession(s);
    try {
      localStorage.setItem(KEY, JSON.stringify(s));
      if (s.token) {
        localStorage.setItem(TOKEN_KEY, s.token);
      }
    } catch {
      /* ignore */
    }
  }, []);

  // Re-verify session against database via /api/v1/auth/me
  const refreshSession = useCallback(async () => {
    let token: string | null = null;
    try {
      token = localStorage.getItem(TOKEN_KEY);
      if (!token) {
        const raw = localStorage.getItem(KEY);
        if (raw) {
          const parsed = JSON.parse(raw);
          token = parsed.token || null;
        }
      }
    } catch {}

    if (!token) {
      setSession(null);
      setReady(true);
      return;
    }

    try {
      const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
      const res = await fetch(`${base}/api/v1/auth/me`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      if (res.ok) {
        const user = await res.json();
        const verifiedSession: Session = {
          role: user.role as UserRole,
          name: user.name,
          email: user.email,
          userId: user.id,
          slug: user.slug,
          token: token,
          onboardingCompleted: user.onboarding_completed,
        };
        setSession(verifiedSession);
        try {
          localStorage.setItem(KEY, JSON.stringify(verifiedSession));
        } catch {}
      } else if (res.status === 401 || res.status === 403) {
        // Token expired or invalid: sign out
        signOut();
      }
    } catch {
      // If backend is unreachable, keep cached session if available
      try {
        const raw = localStorage.getItem(KEY);
        if (raw) setSession(JSON.parse(raw) as Session);
      } catch {}
    } finally {
      setReady(true);
    }
  }, [signOut]);

  useEffect(() => {
    refreshSession();
  }, [refreshSession]);

  return (
    <Ctx.Provider value={{ session, ready, signIn, signOut, refreshSession }}>
      {children}
    </Ctx.Provider>
  );
}

export const useSession = () => useContext(Ctx);
