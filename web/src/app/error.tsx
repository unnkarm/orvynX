"use client";

import { useEffect } from "react";
import Link from "next/link";

export default function ErrorBoundary({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  useEffect(() => {
    console.error("ORVYN App Error:", error);
  }, [error]);

  return (
    <div
      style={{
        minHeight: "70vh",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        padding: "2rem 1rem",
      }}
    >
      <div
        className="panel stack"
        style={{
          maxWidth: "540px",
          width: "100%",
          textAlign: "center",
          padding: "2.5rem 1.75rem",
          boxShadow: "0 4px 12px rgba(0, 0, 0, 0.05)",
        }}
      >
        <span
          className="tag seam"
          style={{ alignSelf: "center", marginBottom: "0.25rem" }}
        >
          System Notice
        </span>
        <h2>Something Went Wrong</h2>
        <p className="muted" style={{ marginTop: "0.5rem" }}>
          We encountered an unexpected error while processing this page. Please try refreshing or return to the home screen.
        </p>

        {error.message && (
          <div
            style={{
              padding: "0.75rem 1rem",
              background: "var(--chalk)",
              borderRadius: "var(--r-sm)",
              border: "1px dashed var(--line)",
              fontSize: "0.8125rem",
              color: "var(--ink-soft)",
              textAlign: "left",
              wordBreak: "break-word",
              marginTop: "0.75rem",
            }}
          >
            <code>{error.message}</code>
          </div>
        )}

        <div
          className="row"
          style={{ justifyContent: "center", marginTop: "1.5rem", gap: "1rem" }}
        >
          <button type="button" className="btn seam" onClick={() => reset()}>
            Try Again
          </button>
          <Link href="/dashboard" className="btn secondary">
            Return to Dashboard
          </Link>
        </div>
      </div>
    </div>
  );
}
