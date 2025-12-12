"""Domain models for the event registration system."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class User:
    """User domain model."""
    user_id: int
    last_name: Optional[str] = None


@dataclass
class Event:
    """Event domain model."""
    id: int
    name: str


@dataclass
class Registration:
    """Registration domain model."""
    user_id: int
    event_id: int

