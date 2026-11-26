from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


TrainingType = Literal["practice", "strength", "conditioning", "recovery"]
MatchFormat = Literal["T20", "ODI", "Test", "Multi-day"]


class TrainingSessionCreate(BaseModel):
    activity_type: TrainingType
    activity_date: date
    title: str = Field(min_length=2, max_length=120)
    duration_minutes: Optional[int] = Field(default=None, ge=1, le=1440)
    notes: Optional[str] = Field(default=None, max_length=1000)


class TrainingSessionResponse(TrainingSessionCreate):
    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: datetime


class OverScore(BaseModel):
    over: int = Field(ge=1, le=100)
    runs: int = Field(ge=0, le=36)
    wickets: int = Field(default=0, ge=0, le=10)
    boundaries: int = Field(default=0, ge=0, le=12)
    legal_balls: int = Field(default=6, ge=0, le=6)


class MatchRecordCreate(BaseModel):
    played_on: date
    opponent: str = Field(min_length=2, max_length=120)
    competition: Optional[str] = Field(default=None, max_length=120)
    match_format: MatchFormat
    innings: list[OverScore] = Field(min_length=1, max_length=100)
    visible_to_scouts: bool = False

    @model_validator(mode="after")
    def validate_over_sequence(self):
        overs = [entry.over for entry in self.innings]
        if overs != list(range(1, len(overs) + 1)):
            raise ValueError("Innings overs must be listed once in order, starting at over 1.")
        if sum(entry.wickets for entry in self.innings) > 10:
            raise ValueError("An innings cannot record more than 10 wickets.")
        return self


class MatchRecordResponse(MatchRecordCreate):
    model_config = ConfigDict(from_attributes=True)

    id: str
    runs: int
    wickets: int
    boundaries: int
    legal_balls: int
    created_at: datetime
