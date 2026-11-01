from typing import List, Optional, Union
from pydantic import BaseModel, Field


class AchievementSchema(BaseModel):
    title: str
    year: int
    issuer: str
    verified: bool = False
    certificate_url: Optional[str] = None

    class Config:
        from_attributes = True


class CareerEntrySchema(BaseModel):
    team: str
    kind: str  # Club, Academy, School, District, State
    from_year: int = Field(..., alias="from")
    to_year: Union[int, str] = Field(..., alias="to")
    note: Optional[str] = None

    class Config:
        populate_by_name = True
        from_attributes = True


class AthleteStatsSchema(BaseModel):
    matches: int = 0
    runs: int = 0
    battingAvg: float = Field(default=0.0, alias="batting_avg")
    strikeRate: float = Field(default=0.0, alias="strike_rate")
    wickets: int = 0
    economy: float = 0.0

    class Config:
        populate_by_name = True
        from_attributes = True


class AthleteBase(BaseModel):
    slug: str
    name: str
    age: int
    ageCategory: str = Field(..., alias="age_category")
    location: str
    role: str
    battingStyle: str = Field(..., alias="batting_style")
    bowlingStyle: str = Field(..., alias="bowling_style")
    level: str
    teams: List[str] = []
    tournaments: List[str] = []
    bio: str = ""
    followers: int = 0
    avatar_url: Optional[str] = None

    class Config:
        populate_by_name = True
        from_attributes = True


class AthleteCreate(AthleteBase):
    stats: Optional[AthleteStatsSchema] = None
    career: Optional[List[CareerEntrySchema]] = []
    achievements: Optional[List[AchievementSchema]] = []


class AthleteUpdate(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = None
    ageCategory: Optional[str] = Field(None, alias="age_category")
    location: Optional[str] = None
    role: Optional[str] = None
    battingStyle: Optional[str] = Field(None, alias="batting_style")
    bowlingStyle: Optional[str] = Field(None, alias="bowling_style")
    level: Optional[str] = None
    teams: Optional[List[str]] = None
    tournaments: Optional[List[str]] = None
    bio: Optional[str] = None
    stats: Optional[AthleteStatsSchema] = None

    class Config:
        populate_by_name = True


class AthleteResponse(AthleteBase):
    id: int
    stats: AthleteStatsSchema
    career: List[CareerEntrySchema] = []
    achievements: List[AchievementSchema] = []

    class Config:
        populate_by_name = True
        from_attributes = True
