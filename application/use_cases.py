"""Application use cases (business logic)."""

from domain.models import User, Event, Registration
from domain.repositories import UserRepository, EventRepository, RegistrationRepository
from application.dto import (
    UpdateUserCommand,
    RegisterEventCommand,
    UnregisterEventCommand,
    ListEventsCommand,
    GetUserRegistrationsCommand,
    SuccessResponse,
    ErrorResponse,
    ListEventsResponse,
    GetUserRegistrationsResponse
)


class UpdateUserDataUseCase:
    """Use case for updating user last name."""
    
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo
    
    def execute(self, command: UpdateUserCommand) -> SuccessResponse | ErrorResponse:
        """Update user last name."""
        user = self.user_repo.get_by_id(command.user_id)
        
        if not user:
            user = User(user_id=command.user_id, last_name=command.last_name)
        else:
            user.last_name = command.last_name
        
        self.user_repo.save(user)
        
        return SuccessResponse(status="ok")


class RegisterForEventUseCase:
    """Use case for registering user for an event."""
    
    def __init__(self, user_repo: UserRepository, event_repo: EventRepository,
                 registration_repo: RegistrationRepository):
        self.user_repo = user_repo
        self.event_repo = event_repo
        self.registration_repo = registration_repo
    
    def execute(self, command: RegisterEventCommand) -> SuccessResponse | ErrorResponse:
        """Register user for an event."""
        # Check if event exists
        event = self.event_repo.get_by_id(command.event_id)
        if not event:
            return ErrorResponse(
                status="error",
                code="event_not_found",
                event_name=None
            )
        
        # Check if already registered
        existing = self.registration_repo.get_by_user_and_event(command.user_id, command.event_id)
        if existing:
            return ErrorResponse(
                status="error",
                code="already_registered",
                event_name=event.name
            )
        
        # Create registration
        registration = Registration(
            user_id=command.user_id,
            event_id=command.event_id
        )
        self.registration_repo.save(registration)
        
        return SuccessResponse(
            status="ok",
            event_name=event.name
        )


class UnregisterFromEventUseCase:
    """Use case for unregistering user from an event."""
    
    def __init__(self, event_repo: EventRepository, registration_repo: RegistrationRepository):
        self.event_repo = event_repo
        self.registration_repo = registration_repo
    
    def execute(self, command: UnregisterEventCommand) -> SuccessResponse | ErrorResponse:
        """Unregister user from an event."""
        # Check if registration exists
        registration = self.registration_repo.get_by_user_and_event(command.user_id, command.event_id)
        if not registration:
            # Get event name for error message
            event = self.event_repo.get_by_id(command.event_id)
            event_name = event.name if event else None
            return ErrorResponse(
                status="error",
                code="not_registered",
                event_name=event_name
            )
        
        # Get event name before deletion
        event = self.event_repo.get_by_id(command.event_id)
        event_name = event.name if event else None
        
        # Delete registration
        self.registration_repo.delete(command.user_id, command.event_id)
        
        return SuccessResponse(
            status="ok",
            event_name=event_name
        )


class ListEventsUseCase:
    """Use case for listing all events."""
    
    def __init__(self, event_repo: EventRepository):
        self.event_repo = event_repo
    
    def execute(self, command: ListEventsCommand) -> ListEventsResponse:
        """Get all events."""
        events = self.event_repo.get_all()
        events_data = [
            {
                "id": e.id,
                "name": e.name
            }
            for e in events
        ]
        return ListEventsResponse(status="ok", events=events_data)


class GetUserRegistrationsUseCase:
    """Use case for getting user registrations."""
    
    def __init__(self, registration_repo: RegistrationRepository, event_repo: EventRepository):
        self.registration_repo = registration_repo
        self.event_repo = event_repo
    
    def execute(self, command: GetUserRegistrationsCommand) -> GetUserRegistrationsResponse:
        """Get all events user is registered for."""
        registrations = self.registration_repo.get_by_user(command.user_id)
        events_data = []
        
        for reg in registrations:
            event = self.event_repo.get_by_id(reg.event_id)
            if event:
                events_data.append({
                    "id": event.id,
                    "name": event.name
                })
        
        return GetUserRegistrationsResponse(status="ok", events=events_data)
