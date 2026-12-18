from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

SessionMode = Literal["in_person", "online"]


class SessionBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    subject: str = Field(..., min_length=2, max_length=100, examples=["Algorithms Exam Prep"])
    organizer_name: str = Field(..., min_length=2, max_length=60, examples=["Aysel"])
    location: str = Field(..., min_length=2, max_length=120, examples=["Room 304"])
    mode: SessionMode = Field(..., examples=["in_person"])
    max_students: int = Field(..., ge=2, le=30, examples=[8])
    duration_hours: float = Field(..., gt=0, le=6, examples=[1.5])
    session_date: date = Field(..., examples=["2026-12-25"])


class SessionCreate(SessionBase):
    is_active: bool = True

    @field_validator("session_date")
    @classmethod
    def check_not_in_past(cls, value: date) -> date:
        if value < date.today():
            raise ValueError("session_date cannot be in the past")
        return value


class SessionUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    subject: Optional[str] = Field(default=None, min_length=2, max_length=100)
    organizer_name: Optional[str] = Field(default=None, min_length=2, max_length=60)
    location: Optional[str] = Field(default=None, min_length=2, max_length=120)
    mode: Optional[SessionMode] = None
    max_students: Optional[int] = Field(default=None, ge=2, le=30)
    duration_hours: Optional[float] = Field(default=None, gt=0, le=6)
    session_date: Optional[date] = None
    is_active: Optional[bool] = None

    @field_validator("session_date")
    @classmethod
    def check_not_in_past(cls, value: Optional[date]) -> Optional[date]:
        if value is not None and value < date.today():
            raise ValueError("session_date cannot be in the past")
        return value


class SessionResponse(SessionBase):
    id: int
    is_active: bool