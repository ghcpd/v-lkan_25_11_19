"""Pydantic schemas for API."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, validator


class EventBase(BaseModel):
    title: str
    description: str
    location: str
    category: Optional[str] = None
    type: Optional[str] = None
    start_time: datetime
    end_time: datetime
    capacity: int

    @validator("capacity")
    def capacity_positive(cls, v):
        if v <= 0:
            raise ValueError("capacity must be positive")
        return v


class EventCreate(EventBase):
    pass


class Event(EventBase):
    id: int
    created_at: datetime
    registered_count: int
    remaining_seats: int
    status: str

    class Config:
        orm_mode = True


class RegistrationBase(BaseModel):
    name: str
    email: EmailStr


class RegistrationCreate(RegistrationBase):
    event_id: int


class Registration(RegistrationBase):
    id: int
    event_id: int
    created_at: datetime

    class Config:
        orm_mode = True
