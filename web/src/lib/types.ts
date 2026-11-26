export type UserRole = "athlete" | "coach" | "scout" | "organization" | "admin";

export type PlayingLevel =
  | "Amateur"
  | "School"
  | "Club"
  | "Academy"
  | "University"
  | "District"
  | "State"
  | "National"
  | "Professional"
  | "Other";

export type AgeCategory = "Under 14" | "Under 16" | "Under 19" | "Under 23" | "Senior";

export interface Achievement {
  id?: number;
  title: string;
  description?: string;
  category?: string;
  year: number;
  issuer: string;
  verified: boolean;
  certificateUrl?: string;
  certificate_url?: string;
  createdAt?: string;
  created_at?: string;
}

export interface CareerEntry {
  id?: number;
  team: string;
  kind: "Club" | "Academy" | "School" | "University" | "District" | "State" | "National" | string;
  roleInTeam?: string;
  role_in_team?: string;
  from?: number;
  from_year?: number;
  to?: number | "Present" | string;
  to_year?: number | "Present" | string;
  note?: string;
  createdAt?: string;
  created_at?: string;
}

export interface AthleteMediaItem {
  id: number;
  mediaType: "image" | "video";
  media_type?: "image" | "video";
  category: "profile_photo" | "match_photo" | "highlight_video" | "certificate" | string;
  url: string;
  title?: string;
  description?: string;
  isPublic: boolean;
  is_public?: boolean;
  createdAt?: string;
  created_at?: string;
}

export interface VideoAnalysisRecord {
  id: string;
  clipName: string;
  videoUrl?: string;
  status: string;
  deliveries?: any[];
  summary?: any;
  mlInsights?: any;
  createdAt?: string;
}

export interface AthleteStats {
  matches: number;
  runs: number;
  battingAvg: number;
  strikeRate: number;
  highestScore?: string | number;
  wickets: number;
  bowlingAvg?: number;
  economy: number;
  bestBowling?: string;
  catches?: number;
  stumpings?: number;
  statsSource?: string;
  statsVerified?: boolean;
}

export interface Athlete {
  id?: number;
  userId?: number;
  slug: string;
  name: string;
  avatarUrl?: string;
  location: string;
  dateOfBirth?: string;
  age: number;
  ageCategory: AgeCategory;
  gender?: string;
  showAge?: boolean;
  showDob?: boolean;
  visibility?: "public" | "scouts_only" | "private" | string;
  openToOpportunities?: boolean;
  recentMatchDate?: string | null;
  bio: string;
  primarySport?: string;
  level: PlayingLevel;
  currentTeam?: string;

  // Cricket specific
  role: string; // Batter, Bowler, All-rounder, Wicketkeeper
  battingStyle: string;
  bowlingStyle: string;
  primaryFormat?: string; // Test, ODI, T20, Multi-format, Other
  yearsOfExperience?: number;
  preferredPosition?: string;

  teams: string[];
  tournaments: string[];
  stats: AthleteStats;
  career: CareerEntry[];
  achievements: Achievement[];
  media?: AthleteMediaItem[];
  analyses?: VideoAnalysisRecord[];
  completionPercentage?: number;
  isOwner?: boolean;
  followers: number;
}

export type OpportunityType =
  | "Trial"
  | "Academy admission"
  | "Club recruitment"
  | "Tournament"
  | "Scholarship"
  | "Sponsorship";

export interface Opportunity {
  id: string;
  type: OpportunityType;
  title: string;
  organization: string;
  location: string;
  deadline: string; // ISO date
  ageCategories: AgeCategory[];
  summary: string;
  reviewed: boolean; // sponsorships are manually reviewed in the MVP
  created_by_user_id?: number | null;
  organization_id?: number | null;
}

export interface ApplicationRecord {
  id: number;
  slug: string;
  listingId: string;
  opportunity_title?: string;
  status: "New" | "Shortlisted" | "Declined" | string;
  applied_at?: string;
}

export interface ScoutProfile {
  id: number;
  user_id: number;
  name?: string;
  email?: string;
  designation: string;
  organization?: string;
  sports_covered: string[];
  location: string;
  experience_years: number;
  accreditations?: string;
  bio?: string;
}

export interface ScoutShortlistItem {
  id: number;
  scout_user_id: number;
  athlete_slug: string;
  notes?: string;
  created_at?: string;
  athlete?: Athlete;
}

export interface ContactRequest {
  id: number;
  sender_user_id: number;
  sender_name?: string;
  sender_organization?: string;
  athlete_slug: string;
  subject: string;
  message: string;
  status: "Pending" | "Accepted" | "Declined";
  created_at?: string;
}

export interface OrganizationProfile {
  id: number;
  user_id: number;
  name: string;
  org_type: string;
  sports_supported: string[];
  location: string;
  contact_person?: string;
  contact_email?: string;
  contact_phone?: string;
  website?: string;
  verification_status: "Verified" | "Pending Verification" | "Suspended" | string;
  about?: string;
  staff_count?: number;
  opportunities_count?: number;
}

export interface StaffMember {
  id: number;
  organization_id: number;
  user_id: number;
  name?: string;
  email?: string;
  role_in_org: "admin" | "recruiter" | "coach" | "staff" | string;
  created_at?: string;
}

export type PostKind = "Match highlight" | "Training update" | "Milestone" | "Update";

export interface Post {
  id: string;
  authorSlug: string;
  kind: PostKind;
  body: string;
  when: string;
  likes: number;
  comments: number;
  shares: number;
  media_url?: string | null;
}
