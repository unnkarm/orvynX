import Image from "next/image";

export interface LogoProps {
  /**
   * - "light": Dark ink wordmark for light surfaces (landing page nav, auth page, light panels)
   * - "dark": Cream wordmark for dark surfaces (sidebar, footer dark panels)
   * - "badge": Emblem on dark badge with dark wordmark
   * - "full": Full vertical stacked lockup (emblem + wordmark + tagline)
   * - "emblem": Just the stylized 'O' emblem with green blade
   */
  variant?: "light" | "dark" | "badge" | "full" | "emblem";
  height?: number;
  className?: string;
  priority?: boolean;
}

export default function Logo({
  variant = "light",
  height = 32,
  className = "",
  priority = false,
}: LogoProps) {
  let src = "/logo-horizontal-light.png";
  let aspectRatio = 669 / 86; // ~7.78

  if (variant === "dark") {
    src = "/logo-horizontal-dark.png";
    aspectRatio = 669 / 86;
  } else if (variant === "badge") {
    src = "/logo-badge-horizontal.png";
    aspectRatio = 556 / 83; // ~6.70
  } else if (variant === "full") {
    src = "/logo-full.png";
    aspectRatio = 664 / 298; // ~2.23
  } else if (variant === "emblem") {
    src = "/logo-emblem.png";
    aspectRatio = 313 / 140; // ~2.24
  }

  const computedWidth = Math.round(height * aspectRatio);

  return (
    <Image
      src={src}
      alt="ORVYN — Talent. Evidence. Opportunity."
      width={computedWidth}
      height={height}
      className={`orvyn-logo ${className}`.trim()}
      priority={priority}
      style={{
        height: `${height}px`,
        width: "auto",
        display: "block",
        objectFit: "contain",
      }}
    />
  );
}
