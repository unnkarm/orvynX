import { notFound } from "next/navigation";
import ProfileView from "@/components/ProfileView";
import { athleteBySlug, athletes } from "@/lib/mock";

export function generateStaticParams() {
  return athletes.map((a) => ({ slug: a.slug }));
}

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const a = athleteBySlug(slug);
  return { title: a ? a.name : "Athlete not found" };
}

export default async function PublicProfile({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const athlete = athleteBySlug(slug);
  if (!athlete) notFound();
  return <ProfileView athlete={athlete} />;
}
