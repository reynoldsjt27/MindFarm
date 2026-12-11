import sqlite3
import json
from pathlib import Path
from contextlib import contextmanager

# Locate the database relative to the MindFarm project directory.
BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "mindfarm.db"


# Open a SQLite connection and enable foreign key enforcement.
# Rows can be accessed by column name rather than only by index.
def get_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# Manage a database transaction: commit on success, roll back on error,
# and always close the connection when finished.
@contextmanager
def transaction():
    conn = get_connection()
    try:
        with conn:
            yield conn
    finally:
        conn.close()


# Create the database directory and both walking skeleton tables.
# Existing tables and records are preserved when the application restarts.
def initialize_database():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    with transaction() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS participant (
                participant_id INTEGER PRIMARY KEY AUTOINCREMENT,
                age_range TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS game_session (
                session_id INTEGER PRIMARY KEY AUTOINCREMENT,
                participant_id INTEGER NOT NULL,
                time_start DATETIME,
                time_end DATETIME,
                questionnaire_data TEXT,
                game_data TEXT,
                FOREIGN KEY (participant_id)
                    REFERENCES participant(participant_id)
            );
        """)


# Insert a participant's age range and return the generated participant ID.
# SQLite automatically assigns the ID and creation timestamp.
def create_participant(age_range):
    with transaction() as conn:
        cursor = conn.execute("""
            INSERT INTO participant (age_range)
            VALUES (?)
        """, (age_range,))
        return cursor.lastrowid


# Create a game session linked to an existing participant.
# Return the generated session ID for subsequent questionnaire and game updates.
def create_session(participant_id):
    with transaction() as conn:
        cursor = conn.execute("""
            INSERT INTO game_session (participant_id)
            VALUES (?)
        """, (participant_id,))
        return cursor.lastrowid


# Convert questionnaire responses into JSON and save them to the session.
# Return True if the session exists and has not already been completed.
def save_questionnaire(session_id, responses):
    with transaction() as conn:
        cursor = conn.execute("""
            UPDATE game_session
            SET questionnaire_data = ?
            WHERE session_id = ? AND time_end IS NULL
        """, (json.dumps(responses), session_id))
        return cursor.rowcount == 1

# Save exported gameplay data and timestamps from Godot.
# Updates the existing game session and marks it as complete.
def end_game(session_id, time_start, time_end, game_data):

    with transaction() as conn:

        cursor = conn.execute("""
            UPDATE game_session
            SET time_start = ?,
                time_end = ?,
                game_data = ?
            WHERE session_id = ?
                AND questionnaire_data IS NOT NULL
                AND time_end IS NULL
        """, (
            time_start,
            time_end,
            json.dumps(game_data),
            session_id
        ))

        return cursor.rowcount == 1

# Join participant and session records to retrieve the results for one session.
# Decode stored JSON into Python objects and return a dictionary.
# Return None if the requested session does not exist.
def get_results(session_id):
    with transaction() as conn:
        row = conn.execute("""
            SELECT p.participant_id, p.age_range, p.created_at,
                   gs.session_id, gs.time_start, gs.time_end,
                   gs.questionnaire_data, gs.game_data
            FROM game_session AS gs
            JOIN participant AS p ON gs.participant_id = p.participant_id
            WHERE gs.session_id = ?
        """, (session_id,)).fetchone()

    if row is None:
        return None

    results = dict(row)
    for field in ("questionnaire_data", "game_data"):
        if results[field] is not None:
            results[field] = json.loads(results[field])
    return results


# Initialize the database when this file is run directly.
# Importing this module into Flask does not execute this block.
if __name__ == "__main__":
    initialize_database()
    print("Database initialized:", DATABASE_PATH)
