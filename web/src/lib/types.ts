export type UserRole = "athlete" | "coach" | "scout" | "organization";

export type PlayingLevel =
  | "School"
  | "Club"
  | "District"
  | "State"
  | "Academy"
  | "Professional";

export type AgeCategory = "Under 14" | "Under 16" | "Under 19" | "Under 23" | "Senior";

export interface Achievement {
  title: string;
  year: number;
  issuer: string;
  verified: boolean;
}

export interface CareerEntry {
  team: string;
  kind: "Club" | "Academy" | "School" | "District" | "State";
  from: number;
  to: number | "Present";
  note?: string;
}

export interface Athlete {
  slug: string;
  name: string;
  age: number;
  ageCategory: AgeCategory;
  location: string;
  role: string; // keys come from the sport module (cricket.ts)
  battingStyle: string;
  bowlingStyle: string;
  level: PlayingLevel;
  teams: string[];
  tournaments: string[];
  stats: {
    matches: number;
    runs: number;
    battingAvg: number;
    strikeRate: number;
    wickets: number;
    economy: number;
  };
  bio: string;
  career: CareerEntry[];
  achievements: Achievement[];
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
