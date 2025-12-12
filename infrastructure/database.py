"""Database setup and connection."""

import sqlite3
from pathlib import Path
from typing import Optional


class Database:
    """Database connection manager."""
    
    def __init__(self, db_path: str = "events.db"):
        self.db_path = db_path
        self._is_memory = db_path == ":memory:"
        self._memory_conn = None
        self._init_database()
    
    def _init_database(self):
        """Initialize database with tables."""
        if self._is_memory:
            # For in-memory database, keep connection alive
            self._memory_conn = sqlite3.connect(self.db_path)
            conn = self._memory_conn
        else:
            conn = sqlite3.connect(self.db_path)
        
        cursor = conn.cursor()
        
        # Users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                last_name TEXT NOT NULL
            )
        """)
        
        # Events table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE
            )
        """)
        
        # Registrations table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS registrations (
                user_id INTEGER NOT NULL,
                event_id INTEGER NOT NULL,
                PRIMARY KEY (user_id, event_id)
            )
        """)
        
        conn.commit()
        
        if not self._is_memory:
            conn.close()
    
    def get_connection(self) -> sqlite3.Connection:
        """Get database connection."""
        if self._is_memory:
            return self._memory_conn
        return sqlite3.connect(self.db_path)
