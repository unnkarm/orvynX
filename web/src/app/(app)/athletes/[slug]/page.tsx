import { notFound } from "next/navigation";
import ProfileView from "@/components/ProfileView";
import { athleteBySlug, athletes } from "@/lib/mock";

export function generateStaticParams() {
  return athletes.map((a) => ({ slug: a.slug }));
}

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const a = athleteBySlug(slug);
  return { title: a ? a.name : "Athlete profile" };
}

export default async function PublicProfile({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  let athlete = athleteBySlug(slug);

  try {
    const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    const res = await fetch(`${base}/api/v1/athletes/${slug}`, { next: { revalidate: 60 } });
    if (res.ok) {
      athlete = await res.json();
    }
  } catch {
    /* fallback to mock */
  }

  if (!athlete) notFound();
  return <ProfileView athlete={athlete} />;
}
