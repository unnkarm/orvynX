import { initials } from "@/lib/mock";

export default function Avatar({ name, large }: { name: string; large?: boolean }) {
  return (
    <span className={large ? "avatar lg" : "avatar"} aria-hidden="true">
      {initials(name)}
    </span>
  );
}
