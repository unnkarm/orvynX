import type { Athlete, Opportunity, Post } from "./types";

/* All people, teams and organisations below are fictional sample data. */

export const athletes: Athlete[] = [
  {
    slug: "aarav-sen",
    name: "Aarav Sen",
    age: 17,
    ageCategory: "Under 19",
    location: "Kolkata, West Bengal",
    role: "Batter",
    battingStyle: "Left-hand bat",
    bowlingStyle: "Does not bowl",
    level: "State",
    teams: ["Maidan Strikers CC", "Eden Valley Academy"],
    tournaments: ["Bengal U19 Cup", "Kolkata Super Division Trophy"],
    stats: { matches: 41, runs: 1688, battingAvg: 46.9, strikeRate: 84.2, wickets: 0, economy: 0 },
    bio: "Top-order left-hander who builds an innings around the first fifteen overs. Working on playing spin off the back foot.",
    career: [
      { team: "Maidan Strikers CC", kind: "Club", from: 2023, to: "Present", note: "Opens the batting in two-day matches." },
      { team: "Eden Valley Academy", kind: "Academy", from: 2022, to: "Present" },
      { team: "St. Aldric's School", kind: "School", from: 2019, to: 2023 },
    ],
    achievements: [
      { title: "Player of the tournament, Bengal U19 Cup", year: 2026, issuer: "Bengal Cricket Association", verified: true },
      { title: "Level 1 fitness assessment", year: 2025, issuer: "Eden Valley Academy", verified: true },
      { title: "Century v Howrah Colts", year: 2026, issuer: "Self-reported", verified: false },
    ],
    followers: 312,
  },
  {
    slug: "meera-iyer",
    name: "Meera Iyer",
    age: 16,
    ageCategory: "Under 16",
    location: "Chennai, Tamil Nadu",
    role: "Bowler",
    battingStyle: "Right-hand bat",
    bowlingStyle: "Right-arm leg-spin",
    level: "District",
    teams: ["Marina Cricket Club"],
    tournaments: ["Tamil Nadu U16 Girls League"],
    stats: { matches: 28, runs: 214, battingAvg: 14.3, strikeRate: 71.0, wickets: 54, economy: 4.1 },
    bio: "Leg-spinner who bowls at a steady pace through the middle overs. Strong control of length on slow pitches.",
    career: [
      { team: "Marina Cricket Club", kind: "Club", from: 2022, to: "Present" },
      { team: "Chennai District U16", kind: "District", from: 2025, to: "Present" },
    ],
    achievements: [
      { title: "Best bowling figures, TN U16 Girls League (6 for 18)", year: 2026, issuer: "TNCA", verified: true },
    ],
    followers: 188,
  },
  {
    slug: "rohan-gill",
    name: "Rohan Gill",
    age: 19,
    ageCategory: "Under 23",
    location: "Ludhiana, Punjab",
    role: "All-rounder",
    battingStyle: "Right-hand bat",
    bowlingStyle: "Right-arm fast",
    level: "State",
    teams: ["Sutlej Royals", "Punjab Under-23"],
    tournaments: ["Punjab U23 One-Day Trophy", "Ludhiana Premier League"],
    stats: { matches: 56, runs: 1204, battingAvg: 31.7, strikeRate: 118.5, wickets: 71, economy: 5.2 },
    bio: "Seam-bowling all-rounder who hits the ball hard from number six. Bowls the death overs for his club.",
    career: [
      { team: "Punjab Under-23", kind: "State", from: 2025, to: "Present" },
      { team: "Sutlej Royals", kind: "Club", from: 2021, to: "Present" },
    ],
    achievements: [
      { title: "Fastest fifty, Punjab U23 One-Day Trophy (21 balls)", year: 2026, issuer: "Punjab Cricket Association", verified: true },
      { title: "BCCI Level 1 umpiring course", year: 2025, issuer: "Self-reported", verified: false },
    ],
    followers: 421,
  },
  {
    slug: "isha-patil",
    name: "Isha Patil",
    age: 18,
    ageCategory: "Under 19",
    location: "Pune, Maharashtra",
    role: "Wicketkeeper",
    battingStyle: "Right-hand bat",
    bowlingStyle: "Does not bowl",
    level: "Academy",
    teams: ["Deccan Gymkhana Academy"],
    tournaments: ["Maharashtra U19 Women's Cup"],
    stats: { matches: 34, runs: 902, battingAvg: 33.4, strikeRate: 92.0, wickets: 0, economy: 0 },
    bio: "Wicketkeeper-batter with quick hands standing up to the stumps. Bats at four or five.",
    career: [
      { team: "Deccan Gymkhana Academy", kind: "Academy", from: 2021, to: "Present" },
    ],
    achievements: [
      { title: "Most dismissals, Maharashtra U19 Women's Cup (14)", year: 2026, issuer: "Maharashtra Cricket Association", verified: true },
    ],
    followers: 259,
  },
  {
    slug: "kabir-nair",
    name: "Kabir Nair",
    age: 14,
    ageCategory: "Under 14",
    location: "Kochi, Kerala",
    role: "All-rounder",
    battingStyle: "Right-hand bat",
    bowlingStyle: "Right-arm off-spin",
    level: "School",
    teams: ["Fort Kochi Juniors"],
    tournaments: ["Kerala Schools Championship"],
    stats: { matches: 19, runs: 388, battingAvg: 27.7, strikeRate: 79.3, wickets: 26, economy: 4.6 },
    bio: "Off-spinner who bats in the middle order. Keen to play more matches on turf.",
    career: [{ team: "Fort Kochi Juniors", kind: "School", from: 2024, to: "Present" }],
    achievements: [
      { title: "Kerala Schools Championship finalist", year: 2026, issuer: "Kerala Schools Sports Council", verified: true },
    ],
    followers: 74,
  },
  {
    slug: "tanvi-rao",
    name: "Tanvi Rao",
    age: 21,
    ageCategory: "Under 23",
    location: "Bengaluru, Karnataka",
    role: "Batter",
    battingStyle: "Right-hand bat",
    bowlingStyle: "Right-arm medium",
    level: "Professional",
    teams: ["Karnataka Women", "Garden City CC"],
    tournaments: ["Senior Women's One Day Trophy", "Karnataka State League"],
    stats: { matches: 63, runs: 2310, battingAvg: 42.8, strikeRate: 88.6, wickets: 9, economy: 5.9 },
    bio: "Middle-order batter who rotates the strike well and finishes chases. Part-time medium pace.",
    career: [
      { team: "Karnataka Women", kind: "State", from: 2024, to: "Present" },
      { team: "Garden City CC", kind: "Club", from: 2020, to: "Present" },
    ],
    achievements: [
      { title: "Highest run-scorer, Karnataka State League", year: 2025, issuer: "KSCA", verified: true },
      { title: "Sports science screening", year: 2026, issuer: "Garden City CC", verified: true },
    ],
    followers: 603,
  },
  {
    slug: "yusuf-khan",
    name: "Yusuf Khan",
    age: 16,
    ageCategory: "Under 16",
    location: "Hyderabad, Telangana",
    role: "Bowler",
    battingStyle: "Left-hand bat",
    bowlingStyle: "Left-arm fast",
    level: "District",
    teams: ["Charminar Cricket Club"],
    tournaments: ["Hyderabad U16 League"],
    stats: { matches: 24, runs: 96, battingAvg: 9.6, strikeRate: 66.0, wickets: 49, economy: 4.4 },
    bio: "Left-arm quick who swings the new ball. Rarely bats above number ten.",
    career: [{ team: "Charminar Cricket Club", kind: "Club", from: 2023, to: "Present" }],
    achievements: [
      { title: "Leading wicket-taker, Hyderabad U16 League", year: 2026, issuer: "Hyderabad Cricket Association", verified: true },
    ],
    followers: 143,
  },
  {
    slug: "diya-bose",
    name: "Diya Bose",
    age: 15,
    ageCategory: "Under 16",
    location: "Kolkata, West Bengal",
    role: "Batter",
    battingStyle: "Right-hand bat",
    bowlingStyle: "Right-arm off-spin",
    level: "Club",
    teams: ["Salt Lake Cricket Club"],
    tournaments: ["Bengal U16 Girls Trophy"],
    stats: { matches: 17, runs: 441, battingAvg: 36.8, strikeRate: 76.5, wickets: 8, economy: 4.9 },
    bio: "Opening batter with a compact stance. Tracking her head position through video review with her coach.",
    career: [{ team: "Salt Lake Cricket Club", kind: "Club", from: 2024, to: "Present" }],
    achievements: [
      { title: "Half-centuries in three consecutive matches", year: 2026, issuer: "Self-reported", verified: false },
    ],
    followers: 96,
  },
];

export const currentAthlete = athletes[0];

export const opportunities: Opportunity[] = [
  {
    id: "op-1",
    type: "Trial",
    title: "Under-19 state squad open trials",
    organization: "Bengal Cricket Association",
    location: "Kolkata, West Bengal",
    deadline: "2026-11-20",
    ageCategories: ["Under 19"],
    summary: "Two-day open trials for batters, bowlers and wicketkeepers. Bring your own kit and a recent medical certificate.",
    reviewed: true,
  },
  {
    id: "op-2",
    type: "Academy admission",
    title: "Residential academy intake, 2027 session",
    organization: "Deccan Gymkhana Academy",
    location: "Pune, Maharashtra",
    deadline: "2026-12-05",
    ageCategories: ["Under 16", "Under 19"],
    summary: "Forty places across boys' and girls' squads, with coaching, schooling support and fitness testing.",
    reviewed: true,
  },
  {
    id: "op-3",
    type: "Club recruitment",
    title: "Recruiting two spinners for the Super Division",
    organization: "Maidan Strikers CC",
    location: "Kolkata, West Bengal",
    deadline: "2026-11-15",
    ageCategories: ["Under 23", "Senior"],
    summary: "Looking for an off-spinner and a leg-spinner for the 2027 league season. Match-day fee and kit provided.",
    reviewed: true,
  },
  {
    id: "op-4",
    type: "Tournament",
    title: "East Zone Under-16 Invitational",
    organization: "Eastern Cricket Forum",
    location: "Guwahati, Assam",
    deadline: "2026-12-12",
    ageCategories: ["Under 16"],
    summary: "Eight-team 40-over tournament. Entry is by team; individual players can register to join a composite side.",
    reviewed: true,
  },
  {
    id: "op-5",
    type: "Scholarship",
    title: "Young cricketer scholarship",
    organization: "Ganga Sports Foundation",
    location: "Pan-India",
    deadline: "2027-01-10",
    ageCategories: ["Under 16", "Under 19"],
    summary: "Covers coaching fees and equipment for one year. Open to players with a district or state record.",
    reviewed: true,
  },
  {
    id: "op-6",
    type: "Sponsorship",
    title: "Equipment sponsorship for emerging batters",
    organization: "Willowline Sports",
    location: "Pan-India",
    deadline: "2027-01-31",
    ageCategories: ["Under 19", "Under 23"],
    summary: "Bat and protective gear package for up to ten players. Listed and reviewed by the Orvyn team.",
    reviewed: true,
  },
  {
    id: "op-7",
    type: "Trial",
    title: "Women's pace bowling camp",
    organization: "Karnataka State Cricket Association",
    location: "Bengaluru, Karnataka",
    deadline: "2026-11-28",
    ageCategories: ["Under 19", "Under 23"],
    summary: "Three-day camp with biomechanics screening. Selected players are invited to winter nets.",
    reviewed: true,
  },
  {
    id: "op-8",
    type: "Sponsorship",
    title: "Travel grant for tournament players",
    organization: "Harbour Mobility",
    location: "Pan-India",
    deadline: "2027-02-15",
    ageCategories: ["Under 16", "Under 19", "Under 23"],
    summary: "Covers travel costs to out-of-state tournaments. Awaiting review before it goes live to all athletes.",
    reviewed: false,
  },
];

export const posts: Post[] = [
  {
    id: "p-1",
    authorSlug: "rohan-gill",
    kind: "Match highlight",
    body: "21-ball fifty against Patiala Colts. Started the over with a dot, then kept the bat straight. Clip is on my profile.",
    when: "2h ago",
    likes: 64,
    comments: 9,
    shares: 5,
  },
  {
    id: "p-2",
    authorSlug: "meera-iyer",
    kind: "Training update",
    body: "Two hours on landing the leg-break on a good length. Coach asked me to hold the seam a touch more upright. Will film it next week.",
    when: "6h ago",
    likes: 38,
    comments: 4,
    shares: 1,
  },
  {
    id: "p-3",
    authorSlug: "isha-patil",
    kind: "Milestone",
    body: "Finished the Maharashtra U19 Women's Cup with 14 dismissals. Thank you to my coaches and the keeping group at Deccan Gymkhana.",
    when: "Yesterday",
    likes: 112,
    comments: 21,
    shares: 12,
  },
  {
    id: "p-4",
    authorSlug: "kabir-nair",
    kind: "Update",
    body: "Looking for a coach in Kochi who works with young off-spinners. Open to a trial session this month.",
    when: "2 days ago",
    likes: 17,
    comments: 6,
    shares: 2,
  },
];

export function athleteBySlug(slug: string): Athlete | undefined {
  return athletes.find((a) => a.slug === slug);
}

export function initials(name: string): string {
  return name
    .split(" ")
    .map((p) => p[0])
    .slice(0, 2)
    .join("");
}

/* ---------- Performance Studio demo report ---------- */

export interface DeliveryReading {
  delivery: number;
  head: number; // head displacement, % of body height
  frontFoot: number; // % of body height
  kneeAngle: number; // degrees at set-up
  torsoLean: number; // degrees from vertical at front-foot landing
}

export const demoReport: { clip: string; deliveries: DeliveryReading[] } = {
  clip: "Sample net session (demo data, not a real analysis)",
  deliveries: [
    { delivery: 1, head: 3.1, frontFoot: 21.4, kneeAngle: 148, torsoLean: 11 },
    { delivery: 2, head: 2.7, frontFoot: 22.0, kneeAngle: 150, torsoLean: 10 },
    { delivery: 3, head: 4.9, frontFoot: 18.6, kneeAngle: 147, torsoLean: 14 },
    { delivery: 4, head: 2.9, frontFoot: 21.8, kneeAngle: 149, torsoLean: 11 },
    { delivery: 5, head: 3.4, frontFoot: 22.3, kneeAngle: 151, torsoLean: 12 },
    { delivery: 6, head: 6.2, frontFoot: 16.9, kneeAngle: 145, torsoLean: 17 },
    { delivery: 7, head: 3.0, frontFoot: 21.1, kneeAngle: 148, torsoLean: 10 },
    { delivery: 8, head: 2.8, frontFoot: 21.9, kneeAngle: 150, torsoLean: 11 },
  ],
};
