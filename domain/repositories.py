"""Repository interfaces (ports) for domain layer."""

from abc import ABC, abstractmethod
from typing import List, Optional
from domain.models import User, Event, Registration


class UserRepository(ABC):
    """Interface for user repository."""
    
    @abstractmethod
    def get_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID."""
        pass
    
    @abstractmethod
    def save(self, user: User) -> None:
        """Save or update user."""
        pass


class EventRepository(ABC):
    """Interface for event repository."""
    
    @abstractmethod
    def get_by_id(self, event_id: int) -> Optional[Event]:
        """Get event by ID."""
        pass
    
    @abstractmethod
    def get_all(self) -> List[Event]:
        """Get all events."""
        pass


class RegistrationRepository(ABC):
    """Interface for registration repository."""
    
    @abstractmethod
    def get_by_user_and_event(self, user_id: int, event_id: int) -> Optional[Registration]:
        """Get registration by user and event."""
        pass
    
    @abstractmethod
    def get_by_user(self, user_id: int) -> List[Registration]:
        """Get all registrations for a user."""
        pass
    
    @abstractmethod
    def save(self, registration: Registration) -> None:
        """Save registration."""
        pass
    
    @abstractmethod
    def delete(self, user_id: int, event_id: int) -> None:
        """Delete registration."""
        pass

