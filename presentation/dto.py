"""Pydantic DTO models for Telegram input validation."""

from pydantic import BaseModel, Field
from typing import Literal


class UpdateUserInput(BaseModel):
    """Input DTO from Telegram for user update."""
    type: Literal["update_user"]
    user_id: int = Field(..., gt=0)
    last_name: str = Field(..., min_length=1, max_length=100)


class RegisterEventInput(BaseModel):
    """Input DTO from Telegram for event registration."""
    type: Literal["register_event"]
    user_id: int = Field(..., gt=0)
    event_id: int = Field(..., gt=0)


class UnregisterEventInput(BaseModel):
    """Input DTO from Telegram for event unregistration."""
    type: Literal["unregister_event"]
    user_id: int = Field(..., gt=0)
    event_id: int = Field(..., gt=0)


class ListEventsInput(BaseModel):
    """Input DTO from Telegram for listing events."""
    type: Literal["list_events"]
