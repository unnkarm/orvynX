from typing import Any, List, Optional, Union
from pydantic import AliasChoices, BaseModel, ConfigDict, Field


class AchievementSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: Optional[int] = None
    title: str
    year: int
    issuer: str
    verified: bool = False
    certificate_url: Optional[str] = Field(None, validation_alias=AliasChoices("certificate_url", "certificateUrl"))
    description: Optional[str] = None
    category: Optional[str] = "Tournament participation"
    created_at: Optional[Any] = None


class AchievementCreate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    title: str
    year: int
    issuer: str
    verified: bool = False
    certificate_url: Optional[str] = Field(None, validation_alias=AliasChoices("certificate_url", "certificateUrl"))
    description: Optional[str] = None
    category: Optional[str] = "Tournament participation"


class AchievementUpdate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    title: Optional[str] = None
    year: Optional[int] = None
    issuer: Optional[str] = None
    verified: Optional[bool] = None
    certificate_url: Optional[str] = Field(None, validation_alias=AliasChoices("certificate_url", "certificateUrl"))
    description: Optional[str] = None
    category: Optional[str] = None


class CareerEntrySchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True, from_attributes=True)

    id: Optional[int] = None
    team: str
    kind: str = "Club"  # Club, Academy, School, District, State, University, National
    role_in_team: Optional[str] = Field(None, validation_alias=AliasChoices("role_in_team", "roleInTeam"))
    from_year: Optional[int] = Field(None, validation_alias=AliasChoices("from_year", "from"))
    to_year: Optional[Union[int, str]] = Field(None, validation_alias=AliasChoices("to_year", "to"))
    note: Optional[str] = None
    created_at: Optional[Any] = None


class CareerEntryCreate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    team: str
    kind: str = "Club"
    role_in_team: Optional[str] = Field(None, validation_alias=AliasChoices("role_in_team", "roleInTeam"))
    from_year: int = Field(..., validation_alias=AliasChoices("from_year", "from"))
    to_year: Union[int, str] = Field("Present", validation_alias=AliasChoices("to_year", "to"))
    note: Optional[str] = None


class CareerEntryUpdate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    team: Optional[str] = None
    kind: Optional[str] = None
    role_in_team: Optional[str] = Field(None, validation_alias=AliasChoices("role_in_team", "roleInTeam"))
    from_year: Optional[int] = Field(None, validation_alias=AliasChoices("from_year", "from"))
    to_year: Optional[Union[int, str]] = Field(None, validation_alias=AliasChoices("to_year", "to"))
    note: Optional[str] = None


class AthleteMediaSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True, from_attributes=True)

    id: Optional[int] = None
    mediaType: str = Field("image", validation_alias=AliasChoices("mediaType", "media_type"))
    category: str = "match_photo"  # profile_photo, match_photo, highlight_video, certificate
    url: str
    title: Optional[str] = None
    description: Optional[str] = None
    isPublic: bool = Field(True, validation_alias=AliasChoices("isPublic", "is_public"))
    createdAt: Optional[Any] = Field(None, validation_alias=AliasChoices("createdAt", "created_at"))


class AthleteMediaCreate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    mediaType: str = Field("image", validation_alias=AliasChoices("mediaType", "media_type"))
    category: str = "match_photo"
    url: str
    title: Optional[str] = None
    description: Optional[str] = None
    isPublic: bool = Field(True, validation_alias=AliasChoices("isPublic", "is_public"))


class AthleteStatsSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True, from_attributes=True)

    matches: Optional[int] = 0
    runs: Optional[int] = 0
    battingAvg: Optional[float] = Field(default=0.0, validation_alias=AliasChoices("battingAvg", "batting_avg"))
    strikeRate: Optional[float] = Field(default=0.0, validation_alias=AliasChoices("strikeRate", "strike_rate"))
    highestScore: Optional[str] = Field(default=None, validation_alias=AliasChoices("highestScore", "highest_score"))
    wickets: Optional[int] = 0
    bowlingAvg: Optional[float] = Field(default=0.0, validation_alias=AliasChoices("bowlingAvg", "bowling_avg"))
    economy: Optional[float] = 0.0
    bestBowling: Optional[str] = Field(default=None, validation_alias=AliasChoices("bestBowling", "best_bowling"))
    catches: Optional[int] = 0
    stumpings: Optional[int] = 0
    statsSource: Optional[str] = Field(default="Self-reported", validation_alias=AliasChoices("statsSource", "stats_source"))
    statsVerified: Optional[bool] = Field(default=False, validation_alias=AliasChoices("statsVerified", "stats_verified"))


class AthleteStatsUpdate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    matches: Optional[int] = None
    runs: Optional[int] = None
    battingAvg: Optional[float] = Field(None, validation_alias=AliasChoices("battingAvg", "batting_avg"))
    strikeRate: Optional[float] = Field(None, validation_alias=AliasChoices("strikeRate", "strike_rate"))
    highestScore: Optional[str] = Field(None, validation_alias=AliasChoices("highestScore", "highest_score"))
    wickets: Optional[int] = None
    bowlingAvg: Optional[float] = Field(None, validation_alias=AliasChoices("bowlingAvg", "bowling_avg"))
    economy: Optional[float] = None
    bestBowling: Optional[str] = Field(None, validation_alias=AliasChoices("bestBowling", "best_bowling"))
    catches: Optional[int] = None
    stumpings: Optional[int] = None
    statsSource: Optional[str] = Field(None, validation_alias=AliasChoices("statsSource", "stats_source"))
    statsVerified: Optional[bool] = Field(None, validation_alias=AliasChoices("statsVerified", "stats_verified"))


class AthleteBase(BaseModel):
    model_config = ConfigDict(populate_by_name=True, from_attributes=True)

    slug: str
    name: str = ""
    avatarUrl: Optional[str] = Field(None, validation_alias=AliasChoices("avatarUrl", "avatar_url"))
    location: str = ""
    dateOfBirth: Optional[str] = Field(None, validation_alias=AliasChoices("dateOfBirth", "date_of_birth"))
    age: Optional[int] = 18
    ageCategory: Optional[str] = Field("Under 19", validation_alias=AliasChoices("ageCategory", "age_category"))
    gender: Optional[str] = None
    showAge: Optional[bool] = Field(True, validation_alias=AliasChoices("showAge", "show_age"))
    showDob: Optional[bool] = Field(False, validation_alias=AliasChoices("showDob", "show_dob"))
    visibility: Optional[str] = "public"  # public, scouts_only, private
    openToOpportunities: Optional[bool] = Field(False, validation_alias=AliasChoices("openToOpportunities", "open_to_opportunities"))
    bio: Optional[str] = ""
    primarySport: Optional[str] = Field("Cricket", validation_alias=AliasChoices("primarySport", "primary_sport"))
    level: Optional[str] = "Club"
    currentTeam: Optional[str] = Field(None, validation_alias=AliasChoices("currentTeam", "current_team"))
    teams: Optional[List[str]] = []
    tournaments: Optional[List[str]] = []
    
    # Cricket Sporting Identity
    role: Optional[str] = "Batter"
    battingStyle: Optional[str] = Field("Right-hand bat", validation_alias=AliasChoices("battingStyle", "batting_style"))
    bowlingStyle: Optional[str] = Field("Does not bowl", validation_alias=AliasChoices("bowlingStyle", "bowling_style"))
    primaryFormat: Optional[str] = Field("T20", validation_alias=AliasChoices("primaryFormat", "primary_format"))
    yearsOfExperience: Optional[int] = Field(0, validation_alias=AliasChoices("yearsOfExperience", "years_of_experience"))
    preferredPosition: Optional[str] = Field(None, validation_alias=AliasChoices("preferredPosition", "preferred_position"))

    followers: Optional[int] = 0


class AthleteCreate(AthleteBase):
    stats: Optional[AthleteStatsSchema] = None
    career: Optional[List[CareerEntrySchema]] = []
    achievements: Optional[List[AchievementSchema]] = []


class AthleteUpdate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    name: Optional[str] = None
    slug: Optional[str] = None
    avatarUrl: Optional[str] = Field(None, validation_alias=AliasChoices("avatarUrl", "avatar_url"))
    location: Optional[str] = None
    dateOfBirth: Optional[str] = Field(None, validation_alias=AliasChoices("dateOfBirth", "date_of_birth"))
    age: Optional[int] = None
    ageCategory: Optional[str] = Field(None, validation_alias=AliasChoices("ageCategory", "age_category"))
    gender: Optional[str] = None
    showAge: Optional[bool] = Field(None, validation_alias=AliasChoices("showAge", "show_age"))
    showDob: Optional[bool] = Field(None, validation_alias=AliasChoices("showDob", "show_dob"))
    visibility: Optional[str] = None
    openToOpportunities: Optional[bool] = Field(None, validation_alias=AliasChoices("openToOpportunities", "open_to_opportunities"))
    bio: Optional[str] = None
    primarySport: Optional[str] = Field(None, validation_alias=AliasChoices("primarySport", "primary_sport"))
    level: Optional[str] = None
    currentTeam: Optional[str] = Field(None, validation_alias=AliasChoices("currentTeam", "current_team"))
    teams: Optional[List[str]] = None
    tournaments: Optional[List[str]] = None
    role: Optional[str] = None
    battingStyle: Optional[str] = Field(None, validation_alias=AliasChoices("battingStyle", "batting_style"))
    bowlingStyle: Optional[str] = Field(None, validation_alias=AliasChoices("bowlingStyle", "bowling_style"))
    primaryFormat: Optional[str] = Field(None, validation_alias=AliasChoices("primaryFormat", "primary_format"))
    yearsOfExperience: Optional[int] = Field(None, validation_alias=AliasChoices("yearsOfExperience", "years_of_experience"))
    preferredPosition: Optional[str] = Field(None, validation_alias=AliasChoices("preferredPosition", "preferred_position"))
    stats: Optional[AthleteStatsSchema] = None


class AthleteResponse(AthleteBase):
    id: int
    userId: Optional[int] = Field(None, validation_alias=AliasChoices("userId", "user_id"))
    recentMatchDate: Optional[str] = None
    stats: Optional[AthleteStatsSchema] = None
    career: Optional[List[CareerEntrySchema]] = []
    achievements: Optional[List[AchievementSchema]] = []
    media: Optional[List[AthleteMediaSchema]] = []
    analyses: Optional[List[dict]] = []
    completionPercentage: Optional[int] = 0
    isOwner: Optional[bool] = False
