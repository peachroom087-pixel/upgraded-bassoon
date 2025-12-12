"""Pydantic DTO models for application layer."""

from pydantic import BaseModel
from typing import Literal, List, Optional


# Request DTOs (сообщения от адаптера к бизнес-логике)
class UpdateUserCommand(BaseModel):
    """Request DTO for user update."""
    type: Literal["update_user"]
    user_id: int
    last_name: str


class RegisterEventCommand(BaseModel):
    """Request DTO for event registration."""
    type: Literal["register_event"]
    user_id: int
    event_id: int


class UnregisterEventCommand(BaseModel):
    """Request DTO for event unregistration."""
    type: Literal["unregister_event"]
    user_id: int
    event_id: int


class ListEventsCommand(BaseModel):
    """Request DTO for listing events."""
    type: Literal["list_events"]


# Response DTOs (ответы от бизнес-логики к адаптеру)
class SuccessResponse(BaseModel):
    """Success response DTO."""
    status: Literal["ok"]
    event_name: Optional[str] = None


class ErrorResponse(BaseModel):
    """Error response DTO."""
    status: Literal["error"]
    code: str
    event_name: Optional[str] = None


class ListEventsResponse(BaseModel):
    """Response DTO for events list."""
    status: Literal["ok"]
    events: List[dict]


class GetUserRegistrationsCommand(BaseModel):
    """Request DTO for getting user registrations."""
    type: Literal["get_user_registrations"]
    user_id: int


class GetUserRegistrationsResponse(BaseModel):
    """Response DTO for user registrations."""
    status: Literal["ok"]
    events: List[dict]
