"use client";

import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from "react";
import type { UserRole } from "./types";

/**
 * Placeholder session. The real app will call the FastAPI auth module and
 * keep a token; for the prototype we only remember the chosen role and name
 * in localStorage so the navigation can adapt.
 */
export interface Session {
  role: UserRole;
  name: string;
  token?: string;
  slug?: string;
  userId?: number;
  email?: string;
}

export interface SessionCtx {
  session: Session | null;
  ready: boolean;
  signIn: (s: Session) => void;
  signOut: () => void;
}

const Ctx = createContext<SessionCtx>({
  session: null,
  ready: false,
  signIn: () => {},
  signOut: () => {},
});

const KEY = "orvyn.session";

export function SessionProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<Session | null>(null);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    try {
      const raw = localStorage.getItem(KEY);
      if (raw) setSession(JSON.parse(raw) as Session);
    } catch {
      /* storage unavailable: stay signed out */
    }
    setReady(true);
  }, []);

  const signIn = useCallback((s: Session) => {
    setSession(s);
    try {
      localStorage.setItem(KEY, JSON.stringify(s));
      if (s.token) {
        localStorage.setItem("orvyn.token", s.token);
      }
    } catch {
      /* ignore */
    }
  }, []);

  const signOut = useCallback(() => {
    setSession(null);
    try {
      localStorage.removeItem(KEY);
      localStorage.removeItem("orvyn.token");
    } catch {
      /* ignore */
    }
  }, []);

  return <Ctx.Provider value={{ session, ready, signIn, signOut }}>{children}</Ctx.Provider>;
}

export const useSession = () => useContext(Ctx);
