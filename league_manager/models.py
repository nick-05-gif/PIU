"""CRUD operations and league standings calculations."""

import sqlite3
from contextlib import contextmanager
from typing import Any

from .database import DEFAULT_DB_NAME, get_connection


@contextmanager
def _connection(db_name: str):
    connection = get_connection(db_name)
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def _rows_as_dicts(cursor: sqlite3.Cursor) -> list[dict[str, Any]]:
    return [dict(row) for row in cursor.fetchall()]


def add_team(name: str, city: str | None, db_name: str = DEFAULT_DB_NAME) -> int:
    """Create a team and return its identifier."""
    try:
        with _connection(db_name) as connection:
            cursor = connection.execute(
                "INSERT INTO teams (name, city) VALUES (?, ?)",
                (name, city),
            )
            return int(cursor.lastrowid)
    except sqlite3.IntegrityError as error:
        raise ValueError(f"Team name already exists or is invalid: {name}") from error


def get_all_teams(db_name: str = DEFAULT_DB_NAME) -> list[dict[str, Any]]:
    """Return all teams ordered by name."""
    with _connection(db_name) as connection:
        cursor = connection.execute(
            "SELECT id, name, city FROM teams ORDER BY name"
        )
        return _rows_as_dicts(cursor)


def delete_team(team_id: int, db_name: str = DEFAULT_DB_NAME) -> None:
    """Delete a team and its players."""
    try:
        with _connection(db_name) as connection:
            cursor = connection.execute("DELETE FROM teams WHERE id = ?", (team_id,))
            if cursor.rowcount == 0:
                raise ValueError(f"Team not found: {team_id}")
    except sqlite3.IntegrityError as error:
        raise ValueError(f"Team {team_id} is used by an existing match") from error


def add_player(
    team_id: int,
    name: str,
    number: int | None,
    position: str | None,
    db_name: str = DEFAULT_DB_NAME,
) -> int:
    """Create a player and return its identifier."""
    try:
        with _connection(db_name) as connection:
            cursor = connection.execute(
                """
                INSERT INTO players (team_id, name, number, position)
                VALUES (?, ?, ?, ?)
                """,
                (team_id, name, number, position),
            )
            return int(cursor.lastrowid)
    except sqlite3.IntegrityError as error:
        raise ValueError(f"Team not found or player is invalid: {team_id}") from error


def get_players_by_team(
    team_id: int, db_name: str = DEFAULT_DB_NAME
) -> list[dict[str, Any]]:
    """Return a team's players ordered by shirt number and name."""
    with _connection(db_name) as connection:
        cursor = connection.execute(
            """
            SELECT id, team_id, name, number, position
            FROM players
            WHERE team_id = ?
            ORDER BY number, name
            """,
            (team_id,),
        )
        return _rows_as_dicts(cursor)


def delete_player(player_id: int, db_name: str = DEFAULT_DB_NAME) -> None:
    """Delete a player."""
    with _connection(db_name) as connection:
        cursor = connection.execute("DELETE FROM players WHERE id = ?", (player_id,))
        if cursor.rowcount == 0:
            raise ValueError(f"Player not found: {player_id}")


def create_match(
    round_number: int,
    home_id: int,
    away_id: int,
    db_name: str = DEFAULT_DB_NAME,
) -> int:
    """Create an unplayed match and return its identifier."""
    if home_id == away_id:
        raise ValueError("A team cannot play against itself")
    try:
        with _connection(db_name) as connection:
            cursor = connection.execute(
                """
                INSERT INTO matches (round_number, home_team_id, away_team_id)
                VALUES (?, ?, ?)
                """,
                (round_number, home_id, away_id),
            )
            return int(cursor.lastrowid)
    except sqlite3.IntegrityError as error:
        raise ValueError("Both teams must exist to create a match") from error


def update_match_score(
    match_id: int,
    home_goals: int,
    away_goals: int,
    db_name: str = DEFAULT_DB_NAME,
) -> None:
    """Set a match score and mark it as played."""
    if home_goals < 0 or away_goals < 0:
        raise ValueError("Goals cannot be negative")
    with _connection(db_name) as connection:
        cursor = connection.execute(
            """
            UPDATE matches
            SET home_goals = ?, away_goals = ?, is_played = 1
            WHERE id = ?
            """,
            (home_goals, away_goals, match_id),
        )
        if cursor.rowcount == 0:
            raise ValueError(f"Match not found: {match_id}")


def delete_all_matches(db_name: str = DEFAULT_DB_NAME) -> None:
    """Delete every match from the current league calendar."""
    with _connection(db_name) as connection:
        connection.execute("DELETE FROM matches")


def get_matches_by_round(
    round_number: int, db_name: str = DEFAULT_DB_NAME
) -> list[dict[str, Any]]:
    """Return all matches in a round."""
    with _connection(db_name) as connection:
        cursor = connection.execute(
            """
            SELECT m.id, m.round_number, m.home_team_id, m.away_team_id,
                   m.home_goals, m.away_goals, m.is_played,
                   home.name AS home_team_name, away.name AS away_team_name
            FROM matches AS m
            JOIN teams AS home ON home.id = m.home_team_id
            JOIN teams AS away ON away.id = m.away_team_id
            WHERE m.round_number = ?
            ORDER BY m.id
            """,
            (round_number,),
        )
        return _rows_as_dicts(cursor)


def get_all_matches(db_name: str = DEFAULT_DB_NAME) -> list[dict[str, Any]]:
    """Return all matches ordered by round and identifier."""
    with _connection(db_name) as connection:
        cursor = connection.execute(
            """
            SELECT m.id, m.round_number, m.home_team_id, m.away_team_id,
                   m.home_goals, m.away_goals, m.is_played,
                   home.name AS home_team_name, away.name AS away_team_name
            FROM matches AS m
            JOIN teams AS home ON home.id = m.home_team_id
            JOIN teams AS away ON away.id = m.away_team_id
            ORDER BY m.round_number, m.id
            """
        )
        return _rows_as_dicts(cursor)


def calculate_standings(db_name: str = DEFAULT_DB_NAME) -> list[dict[str, Any]]:
    """Calculate and rank standings using played matches only."""
    with _connection(db_name) as connection:
        teams = connection.execute(
            "SELECT id, name FROM teams ORDER BY name"
        ).fetchall()
        standings = {
            team["id"]: {
                "team_id": team["id"],
                "team_name": team["name"],
                "PJ": 0,
                "PG": 0,
                "PE": 0,
                "PP": 0,
                "GF": 0,
                "GC": 0,
                "DG": 0,
                "PTS": 0,
            }
            for team in teams
        }
        matches = connection.execute(
            """
            SELECT home_team_id, away_team_id, home_goals, away_goals
            FROM matches
            WHERE is_played = 1
            """
        ).fetchall()

    for match in matches:
        home = standings[match["home_team_id"]]
        away = standings[match["away_team_id"]]
        home_goals = match["home_goals"]
        away_goals = match["away_goals"]

        home["PJ"] += 1
        away["PJ"] += 1
        home["GF"] += home_goals
        home["GC"] += away_goals
        away["GF"] += away_goals
        away["GC"] += home_goals

        if home_goals > away_goals:
            home["PG"] += 1
            home["PTS"] += 3
            away["PP"] += 1
        elif home_goals < away_goals:
            away["PG"] += 1
            away["PTS"] += 3
            home["PP"] += 1
        else:
            home["PE"] += 1
            away["PE"] += 1
            home["PTS"] += 1
            away["PTS"] += 1

    result = list(standings.values())
    for team in result:
        team["DG"] = team["GF"] - team["GC"]
    return sorted(result, key=lambda team: (-team["PTS"], -team["DG"], -team["GF"]))
