"""Tests for application use cases."""

import pytest
import sqlite3
from unittest.mock import Mock
from domain.models import User, Event, Registration
from application.use_cases import (
    UpdateUserDataUseCase,
    RegisterForEventUseCase,
    UnregisterFromEventUseCase,
    ListEventsUseCase
)
from application.dto import (
    UpdateUserCommand,
    RegisterEventCommand,
    UnregisterEventCommand,
    ListEventsCommand,
    SuccessResponse,
    ErrorResponse,
    ListEventsResponse
)
from infrastructure.database import Database
from infrastructure.repositories import (
    SQLiteUserRepository,
    SQLiteEventRepository,
    SQLiteRegistrationRepository
)


class TestUpdateUserDataUseCase:
    """Tests for UpdateUserDataUseCase."""
    
    def test_execute_success(self):
        """Test 1: UpdateUserData - успешное сохранение фамилии."""
        # Arrange - in-memory SQLite
        db = Database(db_path=":memory:")
        user_repo = SQLiteUserRepository(db)
        use_case = UpdateUserDataUseCase(user_repo)
        
        command = UpdateUserCommand(
            type="update_user",
            user_id=123,
            last_name="Иванов"
        )
        
        # Act
        result = use_case.execute(command)
        
        # Assert
        assert isinstance(result, SuccessResponse)
        assert result.status == "ok"
        
        # Verify data was saved
        saved_user = user_repo.get_by_id(123)
        assert saved_user is not None
        assert saved_user.last_name == "Иванов"


class TestRegisterForEventUseCase:
    """Tests for RegisterForEventUseCase."""
    
    def test_execute_success(self):
        """Test 2: RegisterForEvent - успешная регистрация."""
        # Arrange - in-memory SQLite
        db = Database(db_path=":memory:")
        user_repo = SQLiteUserRepository(db)
        event_repo = SQLiteEventRepository(db)
        registration_repo = SQLiteRegistrationRepository(db)
        
        # Add test event
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO events (name) VALUES (?)", ("Конференция",))
        event_id = cursor.lastrowid
        conn.commit()
        if not db._is_memory:
            conn.close()
        
        use_case = RegisterForEventUseCase(user_repo, event_repo, registration_repo)
        command = RegisterEventCommand(
            type="register_event",
            user_id=123,
            event_id=event_id
        )
        
        # Act
        result = use_case.execute(command)
        
        # Assert
        assert isinstance(result, SuccessResponse)
        assert result.status == "ok"
        assert result.event_name == "Конференция"
        
        # Verify registration was created
        registration = registration_repo.get_by_user_and_event(123, event_id)
        assert registration is not None
    
    def test_execute_already_registered(self):
        """Test 3: RegisterForEvent - попытка повторной регистрации."""
        # Arrange - in-memory SQLite
        db = Database(db_path=":memory:")
        user_repo = SQLiteUserRepository(db)
        event_repo = SQLiteEventRepository(db)
        registration_repo = SQLiteRegistrationRepository(db)
        
        # Add test event
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO events (name) VALUES (?)", ("Конференция",))
        event_id = cursor.lastrowid
        conn.commit()
        if not db._is_memory:
            conn.close()
        
        # Create existing registration
        registration = Registration(user_id=123, event_id=event_id)
        registration_repo.save(registration)
        
        use_case = RegisterForEventUseCase(user_repo, event_repo, registration_repo)
        command = RegisterEventCommand(
            type="register_event",
            user_id=123,
            event_id=event_id
        )
        
        # Act
        result = use_case.execute(command)
        
        # Assert
        assert isinstance(result, ErrorResponse)
        assert result.status == "error"
        assert result.code == "already_registered"
        assert result.event_name == "Конференция"


class TestUnregisterFromEventUseCase:
    """Tests for UnregisterFromEventUseCase."""
    
    def test_execute_success(self):
        """Test 4: UnregisterFromEvent - успешная отписка."""
        # Arrange - in-memory SQLite
        db = Database(db_path=":memory:")
        event_repo = SQLiteEventRepository(db)
        registration_repo = SQLiteRegistrationRepository(db)
        
        # Add test event
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO events (name) VALUES (?)", ("Конференция",))
        event_id = cursor.lastrowid
        conn.commit()
        if not db._is_memory:
            conn.close()
        
        # Create existing registration
        registration = Registration(user_id=123, event_id=event_id)
        registration_repo.save(registration)
        
        use_case = UnregisterFromEventUseCase(event_repo, registration_repo)
        command = UnregisterEventCommand(
            type="unregister_event",
            user_id=123,
            event_id=event_id
        )
        
        # Act
        result = use_case.execute(command)
        
        # Assert
        assert isinstance(result, SuccessResponse)
        assert result.status == "ok"
        assert result.event_name == "Конференция"
        
        # Verify registration was deleted
        registration = registration_repo.get_by_user_and_event(123, event_id)
        assert registration is None
    
    def test_execute_not_registered(self):
        """Test 5: UnregisterFromEvent - попытка отписки без регистрации."""
        # Arrange - in-memory SQLite
        db = Database(db_path=":memory:")
        event_repo = SQLiteEventRepository(db)
        registration_repo = SQLiteRegistrationRepository(db)
        
        # Add test event
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO events (name) VALUES (?)", ("Конференция",))
        event_id = cursor.lastrowid
        conn.commit()
        if not db._is_memory:
            conn.close()
        
        use_case = UnregisterFromEventUseCase(event_repo, registration_repo)
        command = UnregisterEventCommand(
            type="unregister_event",
            user_id=123,
            event_id=event_id
        )
        
        # Act
        result = use_case.execute(command)
        
        # Assert
        assert isinstance(result, ErrorResponse)
        assert result.status == "error"
        assert result.code == "not_registered"
        assert result.event_name == "Конференция"


class TestListEventsUseCase:
    """Tests for ListEventsUseCase."""
    
    def test_execute_success(self):
        """Test 6: ListEvents - получение списка мероприятий."""
        # Arrange - in-memory SQLite
        db = Database(db_path=":memory:")
        event_repo = SQLiteEventRepository(db)
        
        # Add test events
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO events (name) VALUES (?)", ("Конференция",))
        cursor.execute("INSERT INTO events (name) VALUES (?)", ("Воркшоп",))
        cursor.execute("INSERT INTO events (name) VALUES (?)", ("Митап",))
        conn.commit()
        if not db._is_memory:
            conn.close()
        
        use_case = ListEventsUseCase(event_repo)
        command = ListEventsCommand(type="list_events")
        
        # Act
        result = use_case.execute(command)
        
        # Assert
        assert isinstance(result, ListEventsResponse)
        assert result.status == "ok"
        assert len(result.events) == 3
        
        event_names = [e["name"] for e in result.events]
        assert "Конференция" in event_names
        assert "Воркшоп" in event_names
        assert "Митап" in event_names
