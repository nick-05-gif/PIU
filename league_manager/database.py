"""SQLite connection and schema management."""

import sqlite3
from pathlib import Path


DEFAULT_DB_NAME = "league_manager.db"

_SCHEMA = """
CREATE TABLE IF NOT EXISTS teams (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    city TEXT
);

CREATE TABLE IF NOT EXISTS players (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    team_id INTEGER,
    name TEXT NOT NULL,
    number INTEGER,
    position TEXT,
    FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS matches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    round_number INTEGER,
    home_team_id INTEGER,
    away_team_id INTEGER,
    home_goals INTEGER DEFAULT 0,
    away_goals INTEGER DEFAULT 0,
    is_played BOOLEAN DEFAULT 0,
    FOREIGN KEY (home_team_id) REFERENCES teams(id),
    FOREIGN KEY (away_team_id) REFERENCES teams(id)
);
"""


def get_connection(db_name: str = DEFAULT_DB_NAME) -> sqlite3.Connection:
    """Open a SQLite connection with foreign-key checks enabled."""
    connection = sqlite3.connect(Path(db_name))
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db(db_name: str = DEFAULT_DB_NAME) -> sqlite3.Connection:
    """Create the application schema if it does not already exist."""
    connection = get_connection(db_name)
    connection.executescript(_SCHEMA)
    connection.commit()
    return connection
