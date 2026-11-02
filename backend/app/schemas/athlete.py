from typing import List, Optional, Union
from pydantic import AliasChoices, BaseModel, ConfigDict, Field


class AchievementSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    title: str
    year: int
    issuer: str
    verified: bool = False
    certificate_url: Optional[str] = None


class CareerEntrySchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True, from_attributes=True)

    team: str
    kind: str  # Club, Academy, School, District, State
    from_year: int = Field(..., validation_alias=AliasChoices("from_year", "from"))
    to_year: Union[int, str] = Field(..., validation_alias=AliasChoices("to_year", "to"))
    note: Optional[str] = None


class AthleteStatsSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True, from_attributes=True)

    matches: int = 0
    runs: int = 0
    battingAvg: float = Field(default=0.0, validation_alias=AliasChoices("battingAvg", "batting_avg"))
    strikeRate: float = Field(default=0.0, validation_alias=AliasChoices("strikeRate", "strike_rate"))
    wickets: int = 0
    economy: float = 0.0


class AthleteBase(BaseModel):
    model_config = ConfigDict(populate_by_name=True, from_attributes=True)

    slug: str
    name: str
    age: int
    ageCategory: str = Field(..., validation_alias=AliasChoices("ageCategory", "age_category"))
    location: str
    role: str
    battingStyle: str = Field(..., validation_alias=AliasChoices("battingStyle", "batting_style"))
    bowlingStyle: str = Field(..., validation_alias=AliasChoices("bowlingStyle", "bowling_style"))
    level: str
    teams: List[str] = []
    tournaments: List[str] = []
    bio: str = ""
    followers: int = 0
    avatar_url: Optional[str] = None


class AthleteCreate(AthleteBase):
    stats: Optional[AthleteStatsSchema] = None
    career: Optional[List[CareerEntrySchema]] = []
    achievements: Optional[List[AchievementSchema]] = []


class AthleteUpdate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    name: Optional[str] = None
    age: Optional[int] = None
    ageCategory: Optional[str] = Field(None, validation_alias=AliasChoices("ageCategory", "age_category"))
    location: Optional[str] = None
    role: Optional[str] = None
    battingStyle: Optional[str] = Field(None, validation_alias=AliasChoices("battingStyle", "batting_style"))
    bowlingStyle: Optional[str] = Field(None, validation_alias=AliasChoices("bowlingStyle", "bowling_style"))
    level: Optional[str] = None
    teams: Optional[List[str]] = None
    tournaments: Optional[List[str]] = None
    bio: Optional[str] = None
    stats: Optional[AthleteStatsSchema] = None


class AthleteResponse(AthleteBase):
    id: int
    stats: AthleteStatsSchema
    career: List[CareerEntrySchema] = []
    achievements: List[AchievementSchema] = []
