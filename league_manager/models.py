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


def seed_initial_data(db_name: str = DEFAULT_DB_NAME) -> None:
    """Populate an empty database with LaLiga teams, squads, and fixtures."""
    if get_all_teams(db_name):
        return

    teams = (
        (
            "Real Madrid",
            "Madrid",
            (
                ("Courtois", 1, "Goalkeeper (GK)"),
                ("Carvajal", 2, "Right Back (RB)"),
                ("Rüdiger", 22, "Center Back (CB)"),
                ("Militão", 3, "Center Back (CB)"),
                ("Mendy", 23, "Left Back (LB)"),
                ("Tchouaméni", 14, "Defensive Midfielder (CDM)"),
                ("Valverde", 8, "Central Midfielder (CM)"),
                ("Bellingham", 5, "Attacking Midfielder (CAM)"),
                ("Rodrygo", 11, "Right Winger (RW)"),
                ("Vinícius Jr", 7, "Left Winger (LW)"),
                ("Mbappé", 9, "Striker (ST)"),
                ("Lunin", 13, "Goalkeeper (GK)"),
                ("Modric", 10, "Central Midfielder (CM)"),
                ("Brahim", 21, "Attacking Midfielder (CAM)"),
            ),
        ),
        (
            "FC Barcelona",
            "Barcelona",
            (
                ("Ter Stegen", 1, "Goalkeeper (GK)"),
                ("Koundé", 23, "Right Back (RB)"),
                ("Cubarsí", 2, "Center Back (CB)"),
                ("Iñigo Martínez", 5, "Center Back (CB)"),
                ("Balde", 3, "Left Back (LB)"),
                ("Casadó", 17, "Defensive Midfielder (CDM)"),
                ("Pedri", 8, "Central Midfielder (CM)"),
                ("Dani Olmo", 20, "Attacking Midfielder (CAM)"),
                ("Lamine Yamal", 19, "Right Winger (RW)"),
                ("Raphinha", 11, "Left Winger (LW)"),
                ("Lewandowski", 9, "Striker (ST)"),
                ("Iñaki Peña", 13, "Goalkeeper (GK)"),
                ("Gavi", 6, "Central Midfielder (CM)"),
                ("Ferran Torres", 7, "Right Winger (RW)"),
            ),
        ),
        (
            "Atlético de Madrid",
            "Madrid",
            (
                ("Oblak", 13, "Goalkeeper (GK)"),
                ("Marcos Llorente", 14, "Right Back (RB)"),
                ("Giménez", 2, "Center Back (CB)"),
                ("Le Normand", 24, "Center Back (CB)"),
                ("Javi Galán", 21, "Left Back (LB)"),
                ("Koke", 6, "Defensive Midfielder (CDM)"),
                ("De Paul", 5, "Central Midfielder (CM)"),
                ("Griezmann", 7, "Attacking Midfielder (CAM)"),
                ("Giuliano", 22, "Right Winger (RW)"),
                ("Samuel Lino", 12, "Left Winger (LW)"),
                ("Julián Álvarez", 19, "Striker (ST)"),
                ("Musso", 1, "Goalkeeper (GK)"),
                ("Barrios", 8, "Central Midfielder (CM)"),
                ("Sorloth", 9, "Striker (ST)"),
            ),
        ),
        (
            "Athletic Club",
            "Bilbao",
            (
                ("Unai Simón", 1, "Goalkeeper (GK)"),
                ("De Marcos", 18, "Right Back (RB)"),
                ("Vivian", 3, "Center Back (CB)"),
                ("Paredes", 4, "Center Back (CB)"),
                ("Yuri", 17, "Left Back (LB)"),
                ("Ruiz de Galarreta", 16, "Defensive Midfielder (CDM)"),
                ("Jauregizar", 23, "Central Midfielder (CM)"),
                ("Sancet", 8, "Attacking Midfielder (CAM)"),
                ("Iñaki Williams", 9, "Right Winger (RW)"),
                ("Nico Williams", 10, "Left Winger (LW)"),
                ("Guruzeta", 12, "Striker (ST)"),
                ("Agirrezabala", 13, "Goalkeeper (GK)"),
                ("Vesga", 6, "Defensive Midfielder (CDM)"),
                ("Berenguer", 7, "Left Winger (LW)"),
            ),
        ),
        (
            "Real Sociedad",
            "San Sebastián",
            (
                ("Remiro", 1, "Goalkeeper (GK)"),
                ("Aramburu", 19, "Right Back (RB)"),
                ("Zubeldia", 5, "Center Back (CB)"),
                ("Aguerd", 21, "Center Back (CB)"),
                ("Aihen Muñoz", 3, "Left Back (LB)"),
                ("Zubimendi", 4, "Defensive Midfielder (CDM)"),
                ("Sucic", 24, "Central Midfielder (CM)"),
                ("Brais Méndez", 23, "Attacking Midfielder (CAM)"),
                ("Kubo", 14, "Right Winger (RW)"),
                ("Barrenetxea", 7, "Left Winger (LW)"),
                ("Oyarzabal", 10, "Striker (ST)"),
                ("Marrero", 13, "Goalkeeper (GK)"),
                ("Turrientes", 8, "Central Midfielder (CM)"),
                ("Becker", 11, "Right Winger (RW)"),
            ),
        ),
        (
            "Real Betis",
            "Sevilla",
            (
                ("Rui Silva", 1, "Goalkeeper (GK)"),
                ("Sabaly", 23, "Right Back (RB)"),
                ("Bartra", 5, "Center Back (CB)"),
                ("Diego Llorente", 3, "Center Back (CB)"),
                ("Perraud", 15, "Left Back (LB)"),
                ("Johnny Cardoso", 4, "Defensive Midfielder (CDM)"),
                ("Marc Roca", 21, "Central Midfielder (CM)"),
                ("Isco", 22, "Attacking Midfielder (CAM)"),
                ("Fornals", 18, "Right Winger (RW)"),
                ("Abde", 10, "Left Winger (LW)"),
                ("Vitor Roque", 8, "Striker (ST)"),
                ("Adrián", 13, "Goalkeeper (GK)"),
                ("Lo Celso", 20, "Attacking Midfielder (CAM)"),
                ("Chimy Ávila", 9, "Striker (ST)"),
            ),
        ),
        (
            "Villarreal CF",
            "Villarreal",
            (
                ("Diego Conde", 13, "Goalkeeper (GK)"),
                ("Femenía", 17, "Right Back (RB)"),
                ("Albiol", 3, "Center Back (CB)"),
                ("Logan Costa", 2, "Center Back (CB)"),
                ("Cardona", 23, "Left Back (LB)"),
                ("Parejo", 10, "Defensive Midfielder (CDM)"),
                ("Comesaña", 14, "Central Midfielder (CM)"),
                ("Baena", 16, "Attacking Midfielder (CAM)"),
                ("Yeremy Pino", 21, "Right Winger (RW)"),
                ("Ayoze Pérez", 22, "Left Winger (LW)"),
                ("Gerard Moreno", 7, "Striker (ST)"),
                ("Luiz Júnior", 1, "Goalkeeper (GK)"),
                ("Gueye", 18, "Defensive Midfielder (CDM)"),
                ("Pépé", 19, "Right Winger (RW)"),
            ),
        ),
        (
            "Sevilla FC",
            "Sevilla",
            (
                ("Nyland", 13, "Goalkeeper (GK)"),
                ("Carmona", 32, "Right Back (RB)"),
                ("Badé", 22, "Center Back (CB)"),
                ("Marcao", 23, "Center Back (CB)"),
                ("Pedrosa", 3, "Left Back (LB)"),
                ("Gudelj", 6, "Defensive Midfielder (CDM)"),
                ("Lokonga", 12, "Central Midfielder (CM)"),
                ("Saúl", 17, "Attacking Midfielder (CAM)"),
                ("Lukebakio", 11, "Right Winger (RW)"),
                ("Ejuke", 21, "Left Winger (LW)"),
                ("Isaac Romero", 7, "Striker (ST)"),
                ("Álvaro Fernández", 1, "Goalkeeper (GK)"),
                ("Sow", 20, "Central Midfielder (CM)"),
                ("Suso", 10, "Right Winger (RW)"),
            ),
        ),
    )
    round_scores = (
        ((2, 0), (1, 1), (0, 2), (3, 1)),
        ((1, 0), (2, 2), (1, 3), (0, 1)),
        ((3, 1), (0, 0), (2, 1), (1, 2)),
        ((1, 2), (4, 0), (2, 0), (1, 1)),
        ((2, 1), (0, 1), (3, 2), (0, 0)),
    )

    scheduled_results: list[tuple[int, int, int]] = []
    with _connection(db_name) as connection:
        team_ids = []
        for name, city, players in teams:
            cursor = connection.execute(
                "INSERT INTO teams (name, city) VALUES (?, ?)", (name, city)
            )
            team_id = int(cursor.lastrowid)
            team_ids.append(team_id)
            connection.executemany(
                """
                INSERT INTO players (team_id, name, number, position)
                VALUES (?, ?, ?, ?)
                """,
                [(team_id, player, number, position) for player, number, position in players],
            )

        rotation = list(team_ids)
        for round_number in range(1, len(team_ids)):
            for index in range(len(team_ids) // 2):
                home_id = rotation[index]
                away_id = rotation[len(team_ids) - 1 - index]
                cursor = connection.execute(
                    """
                    INSERT INTO matches (round_number, home_team_id, away_team_id)
                    VALUES (?, ?, ?)
                    """,
                    (round_number, home_id, away_id),
                )
                if round_number <= len(round_scores):
                    home_goals, away_goals = round_scores[round_number - 1][index]
                    scheduled_results.append(
                        (int(cursor.lastrowid), home_goals, away_goals)
                    )
            rotation = [rotation[0], rotation[-1], *rotation[1:-1]]

    for match_id, home_goals, away_goals in scheduled_results:
        update_match_score(match_id, home_goals, away_goals, db_name)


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
