"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import type { ReactNode } from "react";
import { useSession } from "@/lib/session";
import type { UserRole } from "@/lib/types";
import Logo from "./Logo";

const icon = (d: string) => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d={d} />
  </svg>
);

interface NavItem {
  href: string;
  label: string;
  svg: ReactNode;
  roles: UserRole[];
}

export default function Shell({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const { session, ready, signOut } = useSession();

  const role: UserRole = session?.role ?? "athlete";

  const homeHref =
    role === "organization"
      ? "/dashboard/organization"
      : role === "scout" || role === "coach"
      ? "/dashboard/scout"
      : "/dashboard/athlete";

  const homeLabel =
    role === "organization"
      ? "Organization Hub"
      : role === "scout" || role === "coach"
      ? "Scout Radar"
      : "Athlete Dashboard";

  const navItems: NavItem[] = [
    {
      href: homeHref,
      label: "Dashboard",
      svg: icon("M3 11l9-8 9 8v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"),
      roles: ["athlete", "coach", "scout", "organization"],
    },
    {
      href: "/profile",
      label: "My athlete profile",
      svg: icon("M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4 21a8 8 0 0 1 16 0"),
      roles: ["athlete"],
    },
    {
      href: "/activity",
      label: "Activity & season",
      svg: icon("M4 19V5m0 14h16M8 15l3-4 3 2 5-7"),
      roles: ["athlete"],
    },
    {
      href: "/community",
      label: "Community",
      svg: icon("M17 20v-2a4 4 0 0 0-4-4H7a4 4 0 0 0-4 4v2M10 10a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM21 20v-2a4 4 0 0 0-3-3.9M16 2.1a4 4 0 0 1 0 7.8"),
      roles: [],
    },
    {
      href: "/studio",
      label: "Performance Studio",
      svg: icon("M23 7l-7 5 7 5zM1 5h15a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H1z"),
      roles: ["athlete", "coach", "scout"],
    },
    {
      href: "/discover",
      label: "Discover athletes",
      svg: icon("M11 19a8 8 0 1 0 0-16 8 8 0 0 0 0 16zM21 21l-4.3-4.3"),
      roles: ["athlete", "coach", "scout", "organization"],
    },
    {
      href: "/opportunities",
      label: "Opportunities",
      svg: icon("M12 2l3 6.5 7 .9-5.2 4.8 1.4 7L12 17.8 5.8 21.2l1.4-7L2 9.4l7-.9z"),
      roles: ["athlete", "coach", "scout", "organization"],
    },
  ];

  const items = navItems.filter((n) => n.roles.includes(role));

  return (
    <div className="shell">
      <aside className="sidebar">
        <Link href="/" className="brand" aria-label="Orvyn home" style={{ display: "flex", alignItems: "center", textDecoration: "none" }}>
          <Logo variant="dark" height={26} priority />
        </Link>
        <nav className="nav" aria-label="Main">
          {items.map((n) => {
            const current = pathname === n.href || (n.href !== "/" && pathname.startsWith(n.href));
            return (
              <Link key={n.href} href={n.href} aria-current={current ? "page" : undefined}>
                {n.svg}
                {n.label}
              </Link>
            );
          })}
        </nav>
        <div className="sidebar-foot">
          {ready && session ? (
            <>
              <span>
                {session.name} ({session.role})
              </span>
              <button
                onClick={() => {
                  signOut();
                  router.push("/");
                }}
              >
                Sign out
              </button>
            </>
          ) : (
            <Link href="/auth" style={{ color: "#fff" }}>
              Sign in
            </Link>
          )}
        </div>
      </aside>
      <main className="main" id="main">
        <header className="app-topbar">
          <span className="app-eyebrow">{role === "organization" ? "Organization workspace" : role === "scout" || role === "coach" ? "Scouting workspace" : "Athlete workspace"}</span>
          <div className="app-user">
            <span>{session?.name || "ORVYN"}</span>
            <span className="avatar" style={{ width: 34, height: 34, fontSize: ".75rem" }}>
              {(session?.name || "OR").slice(0, 2).toUpperCase()}
            </span>
          </div>
        </header>
        {children}
      </main>
      <nav className="bottom-nav" aria-label="Mobile navigation">
        {items.slice(0, 5).map((n) => (
          <Link key={n.href} href={n.href} aria-current={pathname === n.href || pathname.startsWith(n.href) ? "page" : undefined}>
            {n.svg}
            <span>{n.label === "My athlete profile" ? "Profile" : n.label === "Discover athletes" ? "Discover" : n.label}</span>
          </Link>
        ))}
      </nav>
    </div>
  );
}
