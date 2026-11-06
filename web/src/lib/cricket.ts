/**
 * Sport-specific domain module.
 *
 * Everything that is cricket-only (roles, styles, metrics, the analysis
 * protocol) lives here, behind the SportModule interface. A football module
 * would export its own positions, metrics and protocol; the rest of the app
 * reads from `activeSport` and never hardcodes cricket terms.
 */

export interface IndicatorDef {
  key: string;
  label: string;
  unit: string;
  description: string;
  /** Plain statement of what the number does and does not mean. */
  caveat: string;
}

export interface SportModule {
  id: string;
  name: string;
  roles: string[];
  styleGroups: { key: "battingStyle" | "bowlingStyle"; label: string; options: string[] }[];
  statLabels: { key: string; label: string }[];
  analysis: {
    protocol: string[];
    indicators: IndicatorDef[];
  };
}

export const cricket: SportModule = {
  id: "cricket",
  name: "Cricket",
  roles: ["Batter", "Bowler", "All-rounder", "Wicketkeeper"],
  styleGroups: [
    { key: "battingStyle", label: "Batting style", options: ["Right-hand bat", "Left-hand bat"] },
    {
      key: "bowlingStyle",
      label: "Bowling style",
      options: [
        "Right-arm fast",
        "Right-arm medium",
        "Right-arm off-spin",
        "Right-arm leg-spin",
        "Left-arm fast",
        "Left-arm medium",
        "Left-arm orthodox",
        "Left-arm wrist-spin",
        "Does not bowl",
      ],
    },
  ],
  statLabels: [
    { key: "matches", label: "Matches" },
    { key: "runs", label: "Runs" },
    { key: "battingAvg", label: "Batting average" },
    { key: "strikeRate", label: "Strike rate" },
    { key: "highestScore", label: "Highest score" },
    { key: "wickets", label: "Wickets" },
    { key: "bowlingAvg", label: "Bowling average" },
    { key: "economy", label: "Economy" },
    { key: "bestBowling", label: "Best bowling" },
    { key: "catches", label: "Catches" },
    { key: "stumpings", label: "Stumpings" },
  ],
  analysis: {
    protocol: [
      "Film from side-on at the batter's eye level, camera fixed on a tripod.",
      "Keep the full body and the crease in frame for every delivery.",
      "Shoot at 30 frames per second or higher, in daylight.",
      "Record at least eight deliveries per session, from the same angle each time.",
    ],
    indicators: [
      {
        key: "stance",
        label: "Stance consistency",
        unit: "° spread",
        description: "How much the knee and hip angles vary at set-up across deliveries.",
        caveat: "Consistency is not the same as correctness. A coach decides whether the stance itself suits the batter.",
      },
      {
        key: "head",
        label: "Head stability",
        unit: "% of body height",
        description: "Sideways and vertical head movement between set-up and ball release.",
        caveat: "Candidate indicator. Not yet validated against coach-reviewed annotations.",
      },
      {
        key: "frontfoot",
        label: "Front-foot movement",
        unit: "% of body height",
        description: "Distance the front foot travels towards the pitch of the ball.",
        caveat: "Depends on the delivery. Compare like with like (same bowler type and length).",
      },
      {
        key: "posture",
        label: "Batting posture",
        unit: "° from vertical",
        description: "Torso lean at the moment of front-foot landing.",
        caveat: "Needs a true side-on camera angle. Angled footage will distort it.",
      },
    ],
  },
};

/** The one place the app picks its sport. Swap or extend when a second sport arrives. */
export const activeSport: SportModule = cricket;
