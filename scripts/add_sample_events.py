"""Script to add sample events to the database."""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from infrastructure.database import Database


def add_sample_events():
    """Add sample events to database."""
    db = Database()
    
    # Get connection to insert directly
    conn = db.get_connection()
    cursor = conn.cursor()
    
    # Clear existing events (optional)
    cursor.execute("DELETE FROM events")
    
    # Add sample events
    sample_events = [
        "Конференция по Python",
        "Воркшоп по машинному обучению",
        "Митап разработчиков"
    ]
    
    for event_name in sample_events:
        cursor.execute("""
            INSERT INTO events (name)
            VALUES (?)
        """, (event_name,))
    
    conn.commit()
    conn.close()
    
    print("✅ Sample events added successfully!")
    print(f"Added {len(sample_events)} events to the database.")


if __name__ == "__main__":
    add_sample_events()
