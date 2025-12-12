"""Repository implementations (adapters) for infrastructure layer."""

import sqlite3
from typing import List, Optional
from domain.models import User, Event, Registration
from domain.repositories import UserRepository, EventRepository, RegistrationRepository
from infrastructure.database import Database


class SQLiteUserRepository(UserRepository):
    """SQLite implementation of UserRepository."""
    
    def __init__(self, db: Database):
        self.db = db
    
    def get_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID."""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT user_id, last_name FROM users WHERE user_id = ?", (user_id,))
        row = cursor.fetchone()
        if not self.db._is_memory:
            conn.close()
        
        if row:
            return User(user_id=row[0], last_name=row[1])
        return None
    
    def save(self, user: User) -> None:
        """Save or update user."""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO users (user_id, last_name)
            VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                last_name = excluded.last_name
        """, (user.user_id, user.last_name))
        conn.commit()
        if not self.db._is_memory:
            conn.close()


class SQLiteEventRepository(EventRepository):
    """SQLite implementation of EventRepository."""
    
    def __init__(self, db: Database):
        self.db = db
    
    def get_by_id(self, event_id: int) -> Optional[Event]:
        """Get event by ID."""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, name
            FROM events WHERE id = ?
        """, (event_id,))
        row = cursor.fetchone()
        if not self.db._is_memory:
            conn.close()
        
        if row:
            return Event(id=row[0], name=row[1])
        return None
    
    def get_all(self) -> List[Event]:
        """Get all events."""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, name
            FROM events ORDER BY id
        """)
        rows = cursor.fetchall()
        if not self.db._is_memory:
            conn.close()
        
        return [
            Event(id=row[0], name=row[1])
            for row in rows
        ]


class SQLiteRegistrationRepository(RegistrationRepository):
    """SQLite implementation of RegistrationRepository."""
    
    def __init__(self, db: Database):
        self.db = db
    
    def get_by_user_and_event(self, user_id: int, event_id: int) -> Optional[Registration]:
        """Get registration by user and event."""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT user_id, event_id
            FROM registrations
            WHERE user_id = ? AND event_id = ?
        """, (user_id, event_id))
        row = cursor.fetchone()
        if not self.db._is_memory:
            conn.close()
        
        if row:
            return Registration(
                user_id=row[0],
                event_id=row[1]
            )
        return None
    
    def get_by_user(self, user_id: int) -> List[Registration]:
        """Get all registrations for a user."""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT user_id, event_id
            FROM registrations
            WHERE user_id = ?
            ORDER BY event_id
        """, (user_id,))
        rows = cursor.fetchall()
        if not self.db._is_memory:
            conn.close()
        
        return [
            Registration(
                user_id=row[0],
                event_id=row[1]
            )
            for row in rows
        ]
    
    def save(self, registration: Registration) -> None:
        """Save registration."""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO registrations (user_id, event_id)
            VALUES (?, ?)
        """, (
            registration.user_id,
            registration.event_id
        ))
        conn.commit()
        if not self.db._is_memory:
            conn.close()
    
    def delete(self, user_id: int, event_id: int) -> None:
        """Delete registration."""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            DELETE FROM registrations
            WHERE user_id = ? AND event_id = ?
        """, (user_id, event_id))
        conn.commit()
        if not self.db._is_memory:
            conn.close()
