#!/usr/bin/env python3
"""
Script to clear old Better Auth sessions from the database that may be causing authentication issues.
"""

import sqlite3
import os
from datetime import datetime, timedelta
import time

def clear_old_sessions():
    """Clear expired or problematic sessions from the auth.db database."""

    # Path to the Better Auth SQLite database
    db_path = os.path.join(os.getcwd(), "auth.db")

    if not os.path.exists(db_path):
        print(f"Database not found at {db_path}")
        return False

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Check if session table exists
        cursor.execute("""
            SELECT name FROM sqlite_master
            WHERE type='table' AND name='session'
        """)

        if not cursor.fetchone():
            print("Session table not found in database")
            conn.close()
            return False

        # Count total sessions before cleanup
        cursor.execute("SELECT COUNT(*) FROM session")
        total_before = cursor.fetchone()[0]

        # Calculate thresholds as Unix timestamps
        current_timestamp = int(time.time())
        expired_threshold = current_timestamp - (24 * 60 * 60)  # 1 day ago
        old_threshold = current_timestamp - (7 * 24 * 60 * 60)  # 7 days ago

        # Delete expired sessions (older than 1 day)
        cursor.execute("""
            DELETE FROM session
            WHERE expiresAt < ?
        """, (expired_threshold,))

        # Also delete sessions older than 7 days as a safety measure
        cursor.execute("""
            DELETE FROM session
            WHERE createdAt < ?
        """, (old_threshold,))

        conn.commit()

        # Count sessions after cleanup
        cursor.execute("SELECT COUNT(*) FROM session")
        total_after = cursor.fetchone()[0]

        print(f"Cleared old sessions: {total_before} -> {total_after}")
        print(f"Removed {total_before - total_after} old/invalid sessions")

        conn.close()
        return True

    except Exception as e:
        print(f"Error clearing sessions: {e}")
        return False

if __name__ == "__main__":
    print("Clearing old Better Auth sessions...")
    success = clear_old_sessions()
    if success:
        print("Successfully cleared old sessions!")
    else:
        print("Failed to clear sessions.")

