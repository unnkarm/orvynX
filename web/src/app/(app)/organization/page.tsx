"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

export default function OrganizationPageRedirect() {
  const router = useRouter();

  useEffect(() => {
    router.replace("/dashboard/organization");
  }, [router]);

  return (
    <div style={{ display: "flex", justifyContent: "center", alignItems: "center", minHeight: "50vh" }}>
      <div className="panel stack" style={{ textAlign: "center", maxWidth: 400 }}>
        <p className="muted">Redirecting to Organization Hub...</p>
      </div>
    </div>
  );
}
