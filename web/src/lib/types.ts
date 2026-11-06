export type UserRole = "athlete" | "coach" | "scout" | "organization";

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
}
