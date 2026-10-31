import ProfileView from "@/components/ProfileView";
import { currentAthlete } from "@/lib/mock";

export const metadata = { title: "My athlete profile" };

export default function MyProfile() {
  return <ProfileView athlete={currentAthlete} own />;
}
