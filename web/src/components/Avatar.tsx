"use client";

import { useState } from "react";

export function getInitials(name: string): string {
  if (!name) return "O";
  return name
    .trim()
    .split(/\s+/)
    .map((p) => p[0])
    .filter(Boolean)
    .slice(0, 2)
    .join("")
    .toUpperCase();
}

export default function Avatar({
  name,
  src,
  large,
}: {
  name: string;
  src?: string;
  large?: boolean;
}) {
  const [imgError, setImgError] = useState(false);
  const cls = large ? "avatar lg" : "avatar";

  if (src && !imgError) {
    const apiBase = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    const fullSrc = src.startsWith("http")
      ? src
      : src.startsWith("/media/")
      ? `${apiBase}${src}`
      : src;

    return (
      <img
        src={fullSrc}
        alt={name}
        className={cls}
        style={{ objectFit: "cover", display: "inline-block" }}
        onError={() => setImgError(true)}
      />
    );
  }

  return (
    <span className={cls} aria-hidden="true">
      {getInitials(name)}
    </span>
  );
}
