"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useSession } from "@/lib/session";

export default function DashboardRedirect() {
  const router = useRouter();
  const { session, ready } = useSession();

  useEffect(() => {
    if (!ready) return;

    if (!session) {
      router.replace("/auth");
      return;
    }

    if (session.role === "organization") {
      router.replace("/dashboard/organization");
    } else if (session.role === "scout" || session.role === "coach") {
      router.replace("/dashboard/scout");
    } else {
      router.replace("/dashboard/athlete");
    }
  }, [ready, session, router]);

  return (
    <div style={{ display: "flex", justifyContent: "center", alignItems: "center", minHeight: "50vh" }}>
      <div className="panel stack" style={{ textAlign: "center", maxWidth: 400 }}>
        <p className="muted">Redirecting to your role dashboard...</p>
      </div>
    </div>
  );
}
