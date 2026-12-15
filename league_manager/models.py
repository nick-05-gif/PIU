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
        (
            "Girona FC",
            "Girona",
            (
                ("Gazzaniga", 13, "Goalkeeper (GK)"),
                ("Arnau Martínez", 4, "Right Back (RB)"),
                ("David López", 5, "Center Back (CB)"),
                ("Krejci", 18, "Center Back (CB)"),
                ("Miguel Gutiérrez", 3, "Left Back (LB)"),
                ("Oriol Romeu", 14, "Defensive Midfielder (CDM)"),
                ("Yangel Herrera", 21, "Central Midfielder (CM)"),
                ("Iván Martín", 23, "Attacking Midfielder (CAM)"),
                ("Tsygankov", 8, "Right Winger (RW)"),
                ("Bryan Gil", 20, "Left Winger (LW)"),
                ("Abel Ruiz", 9, "Striker (ST)"),
                ("Pau López", 25, "Goalkeeper (GK)"),
                ("Van de Beek", 6, "Central Midfielder (CM)"),
                ("Stuani", 7, "Striker (ST)"),
            ),
        ),
        (
            "RCD Mallorca",
            "Palma",
            (
                ("Greif", 1, "Goalkeeper (GK)"),
                ("Maffeo", 23, "Right Back (RB)"),
                ("Valjent", 24, "Center Back (CB)"),
                ("Raíllo", 21, "Center Back (CB)"),
                ("Mojica", 22, "Left Back (LB)"),
                ("Samú Costa", 12, "Defensive Midfielder (CDM)"),
                ("Morlanes", 8, "Central Midfielder (CM)"),
                ("Dani Rodríguez", 14, "Attacking Midfielder (CAM)"),
                ("Robert Navarro", 27, "Right Winger (RW)"),
                ("Darder", 10, "Left Winger (LW)"),
                ("Muriqi", 7, "Striker (ST)"),
                ("Leo Román", 13, "Goalkeeper (GK)"),
                ("Mascarell", 5, "Defensive Midfielder (CDM)"),
                ("Larin", 17, "Striker (ST)"),
            ),
        ),
        (
            "CA Osasuna",
            "Pamplona",
            (
                ("Sergio Herrera", 1, "Goalkeeper (GK)"),
                ("Areso", 12, "Right Back (RB)"),
                ("Catena", 24, "Center Back (CB)"),
                ("Boyomo", 22, "Center Back (CB)"),
                ("Juan Cruz", 3, "Left Back (LB)"),
                ("Torró", 6, "Defensive Midfielder (CDM)"),
                ("Moncayola", 7, "Central Midfielder (CM)"),
                ("Aimar Oroz", 10, "Attacking Midfielder (CAM)"),
                ("Rubén García", 14, "Right Winger (RW)"),
                ("Bryan Zaragoza", 19, "Left Winger (LW)"),
                ("Budimir", 17, "Striker (ST)"),
                ("Aitor Fernández", 13, "Goalkeeper (GK)"),
                ("Ibáñez", 8, "Central Midfielder (CM)"),
                ("Raúl García", 9, "Striker (ST)"),
            ),
        ),
        (
            "RC Celta de Vigo",
            "Vigo",
            (
                ("Guaita", 13, "Goalkeeper (GK)"),
                ("Mingueza", 3, "Right Back (RB)"),
                ("Starfelt", 2, "Center Back (CB)"),
                ("Marcos Alonso", 20, "Center Back (CB)"),
                ("Hugo Álvarez", 30, "Left Back (LB)"),
                ("Beltrán", 8, "Defensive Midfielder (CDM)"),
                ("Moriba", 6, "Central Midfielder (CM)"),
                ("Iago Aspas", 10, "Attacking Midfielder (CAM)"),
                ("Bamba", 17, "Right Winger (RW)"),
                ("Swedberg", 19, "Left Winger (LW)"),
                ("Borja Iglesias", 7, "Striker (ST)"),
                ("Iván Villar", 1, "Goalkeeper (GK)"),
                ("Sotelo", 4, "Central Midfielder (CM)"),
                ("Douvikas", 9, "Striker (ST)"),
            ),
        ),
        (
            "Rayo Vallecano",
            "Madrid",
            (
                ("Batalla", 13, "Goalkeeper (GK)"),
                ("Ratiu", 2, "Right Back (RB)"),
                ("Lejeune", 24, "Center Back (CB)"),
                ("Mumin", 16, "Center Back (CB)"),
                ("Pep Chavarría", 3, "Left Back (LB)"),
                ("Óscar Valentín", 23, "Defensive Midfielder (CDM)"),
                ("Unai López", 17, "Central Midfielder (CM)"),
                ("Isi Palazón", 7, "Attacking Midfielder (CAM)"),
                ("De Frutos", 19, "Right Winger (RW)"),
                ("Álvaro García", 18, "Left Winger (LW)"),
                ("Camello", 14, "Striker (ST)"),
                ("Cárdenas", 1, "Goalkeeper (GK)"),
                ("Pathé Ciss", 6, "Defensive Midfielder (CDM)"),
                ("Embarba", 21, "Right Winger (RW)"),
            ),
        ),
        (
            "Deportivo Alavés",
            "Vitoria-Gasteiz",
            (
                ("Sivera", 1, "Goalkeeper (GK)"),
                ("Tenaglia", 14, "Right Back (RB)"),
                ("Abqar", 5, "Center Back (CB)"),
                ("Sedlar", 4, "Center Back (CB)"),
                ("Manu Sánchez", 3, "Left Back (LB)"),
                ("Antonio Blanco", 8, "Defensive Midfielder (CDM)"),
                ("Guevara", 6, "Central Midfielder (CM)"),
                ("Guridi", 18, "Attacking Midfielder (CAM)"),
                ("Carlos Vicente", 7, "Right Winger (RW)"),
                ("Conechny", 11, "Left Winger (LW)"),
                ("Kike García", 17, "Striker (ST)"),
                ("Owono", 13, "Goalkeeper (GK)"),
                ("Jordán", 24, "Central Midfielder (CM)"),
                ("Toni Martínez", 9, "Striker (ST)"),
            ),
        ),
        (
            "UD Las Palmas",
            "Las Palmas",
            (
                ("Cillessen", 1, "Goalkeeper (GK)"),
                ("Viti", 18, "Right Back (RB)"),
                ("Álex Suárez", 4, "Center Back (CB)"),
                ("McKenna", 15, "Center Back (CB)"),
                ("Mika Mármol", 3, "Left Back (LB)"),
                ("Essugo", 29, "Defensive Midfielder (CDM)"),
                ("Kirian", 20, "Central Midfielder (CM)"),
                ("Moleiro", 10, "Attacking Midfielder (CAM)"),
                ("Sandro", 19, "Right Winger (RW)"),
                ("Januzaj", 24, "Left Winger (LW)"),
                ("Fábio Silva", 37, "Striker (ST)"),
                ("Horkas", 13, "Goalkeeper (GK)"),
                ("Javi Muñoz", 5, "Central Midfielder (CM)"),
                ("McBurnie", 16, "Striker (ST)"),
            ),
        ),
        (
            "Valencia CF",
            "Valencia",
            (
                ("Mamardashvili", 25, "Goalkeeper (GK)"),
                ("Foulquier", 20, "Right Back (RB)"),
                ("Mosquera", 3, "Center Back (CB)"),
                ("Tárrega", 15, "Center Back (CB)"),
                ("Gayà", 14, "Left Back (LB)"),
                ("Pepelu", 18, "Defensive Midfielder (CDM)"),
                ("Barrenechea", 5, "Central Midfielder (CM)"),
                ("Javi Guerra", 8, "Attacking Midfielder (CAM)"),
                ("Diego López", 16, "Right Winger (RW)"),
                ("Luis Rioja", 22, "Left Winger (LW)"),
                ("Hugo Duro", 9, "Striker (ST)"),
                ("Dimitrievski", 13, "Goalkeeper (GK)"),
                ("André Almeida", 10, "Attacking Midfielder (CAM)"),
                ("Dani Gómez", 19, "Striker (ST)"),
            ),
        ),
        (
            "Getafe CF",
            "Getafe",
            (
                ("David Soria", 13, "Goalkeeper (GK)"),
                ("Iglesias", 21, "Right Back (RB)"),
                ("Djené", 2, "Center Back (CB)"),
                ("Alderete", 15, "Center Back (CB)"),
                ("Diego Rico", 16, "Left Back (LB)"),
                ("Luis Milla", 5, "Defensive Midfielder (CDM)"),
                ("Arambarri", 8, "Central Midfielder (CM)"),
                ("Uche", 6, "Attacking Midfielder (CAM)"),
                ("Carles Pérez", 17, "Right Winger (RW)"),
                ("Sola", 7, "Left Winger (LW)"),
                ("Borja Mayoral", 9, "Striker (ST)"),
                ("Letácek", 1, "Goalkeeper (GK)"),
                ("Yellu", 20, "Central Midfielder (CM)"),
                ("Bertug", 19, "Striker (ST)"),
            ),
        ),
        (
            "RCD Espanyol",
            "Barcelona",
            (
                ("Joan García", 1, "Goalkeeper (GK)"),
                ("Omar El Hilali", 23, "Right Back (RB)"),
                ("Kumbulla", 4, "Center Back (CB)"),
                ("Cabrera", 6, "Center Back (CB)"),
                ("Carlos Romero", 22, "Left Back (LB)"),
                ("Kral", 20, "Defensive Midfielder (CDM)"),
                ("Pol Lozano", 10, "Central Midfielder (CM)"),
                ("Aguado", 18, "Attacking Midfielder (CAM)"),
                ("Jofre", 17, "Right Winger (RW)"),
                ("Puado", 7, "Left Winger (LW)"),
                ("Veliz", 9, "Striker (ST)"),
                ("Pacheco", 13, "Goalkeeper (GK)"),
                ("Gragera", 15, "Defensive Midfielder (CDM)"),
                ("Cheddira", 16, "Striker (ST)"),
            ),
        ),
        (
            "CD Leganés",
            "Leganés",
            (
                ("Dmitrovic", 13, "Goalkeeper (GK)"),
                ("Rosier", 12, "Right Back (RB)"),
                ("Sergio González", 6, "Center Back (CB)"),
                ("Nastasic", 22, "Center Back (CB)"),
                ("Javi Hernández", 20, "Left Back (LB)"),
                ("Tapia", 5, "Defensive Midfielder (CDM)"),
                ("Neyou", 17, "Central Midfielder (CM)"),
                ("Óscar Rodríguez", 7, "Attacking Midfielder (CAM)"),
                ("Juan Cruz", 11, "Right Winger (RW)"),
                ("Dani Raba", 10, "Left Winger (LW)"),
                ("Haller", 18, "Striker (ST)"),
                ("Juan Soriano", 1, "Goalkeeper (GK)"),
                ("Cissé", 8, "Central Midfielder (CM)"),
                ("Miguel de la Fuente", 9, "Striker (ST)"),
            ),
        ),
        (
            "Real Valladolid CF",
            "Valladolid",
            (
                ("Hein", 13, "Goalkeeper (GK)"),
                ("Luis Pérez", 2, "Right Back (RB)"),
                ("Javi Sánchez", 5, "Center Back (CB)"),
                ("Torres", 3, "Center Back (CB)"),
                ("Lucas Rosa", 22, "Left Back (LB)"),
                ("Juric", 20, "Defensive Midfielder (CDM)"),
                ("Mario Martín", 12, "Central Midfielder (CM)"),
                ("Amallah", 21, "Attacking Midfielder (CAM)"),
                ("Raúl Moro", 11, "Right Winger (RW)"),
                ("Machís", 18, "Left Winger (LW)"),
                ("Sylla", 7, "Striker (ST)"),
                ("André Ferreira", 1, "Goalkeeper (GK)"),
                ("Kike Pérez", 8, "Central Midfielder (CM)"),
                ("Marcos André", 9, "Striker (ST)"),
            ),
        ),
    )
    strength_order = (
        "Real Madrid",
        "FC Barcelona",
        "Atlético de Madrid",
        "Athletic Club",
        "Real Sociedad",
        "Real Betis",
        "Villarreal CF",
        "Sevilla FC",
        "Girona FC",
        "RCD Mallorca",
        "CA Osasuna",
        "RC Celta de Vigo",
        "Rayo Vallecano",
        "Deportivo Alavés",
        "UD Las Palmas",
        "Valencia CF",
        "Getafe CF",
        "RCD Espanyol",
        "CD Leganés",
        "Real Valladolid CF",
    )

    with _connection(db_name) as connection:
        team_ids_by_name: dict[str, int] = {}
        for name, city, players in teams:
            cursor = connection.execute(
                "INSERT INTO teams (name, city) VALUES (?, ?)", (name, city)
            )
            team_id = int(cursor.lastrowid)
            team_ids_by_name[name] = team_id
            connection.executemany(
                """
                INSERT INTO players (team_id, name, number, position)
                VALUES (?, ?, ?, ?)
                """,
                [(team_id, player, number, position) for player, number, position in players],
            )

        rotation = list(team_ids_by_name.values())
        first_leg_fixtures: list[list[tuple[int, int]]] = []
        for _round_number in range(1, len(teams)):
            fixtures = []
            for index in range(len(rotation) // 2):
                fixtures.append(
                    (rotation[index], rotation[len(rotation) - 1 - index])
                )
            first_leg_fixtures.append(fixtures)
            rotation = [rotation[0], rotation[-1], *rotation[1:-1]]

        fixtures_by_round = first_leg_fixtures + [
            [(away_id, home_id) for home_id, away_id in fixtures]
            for fixtures in first_leg_fixtures
        ]
        team_name_by_id = {
            team_id: name for name, team_id in team_ids_by_name.items()
        }
        team_strength = {
            name: len(strength_order) - index
            for index, name in enumerate(strength_order)
        }

        for round_number, fixtures in enumerate(fixtures_by_round, start=1):
            for match_index, (home_id, away_id) in enumerate(fixtures):
                if round_number <= 35:
                    # Small deterministic swings add variety while keeping strength influential.
                    home_strength = team_strength[team_name_by_id[home_id]]
                    away_strength = team_strength[team_name_by_id[away_id]]
                    strength_gap = home_strength - away_strength
                    fixture_seed = (
                        round_number * 31
                        + match_index * 17
                        + home_strength * 7
                        + away_strength * 13
                    )
                    home_noise = ((fixture_seed % 9) - 4) * 0.18
                    away_noise = (((fixture_seed * 3) % 9) - 4) * 0.17
                    home_goals = max(
                        0,
                        min(5, int(1.55 + strength_gap * 0.055 + home_noise + 0.5)),
                    )
                    away_goals = max(
                        0,
                        min(5, int(1.10 - strength_gap * 0.035 + away_noise + 0.5)),
                    )
                    is_played = 1
                else:
                    home_goals = away_goals = 0
                    is_played = 0

                connection.execute(
                    """
                    INSERT INTO matches (
                        round_number, home_team_id, away_team_id,
                        home_goals, away_goals, is_played
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        round_number,
                        home_id,
                        away_id,
                        home_goals,
                        away_goals,
                        is_played,
                    ),
                )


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
            duplicate_name = connection.execute(
                """
                SELECT 1
                FROM players
                WHERE team_id = ? AND LOWER(TRIM(name)) = LOWER(TRIM(?))
                LIMIT 1
                """,
                (team_id, name),
            ).fetchone()
            if duplicate_name is not None:
                raise ValueError("A player with this name already exists in this team.")

            if number is not None:
                duplicate_number = connection.execute(
                    """
                    SELECT 1
                    FROM players
                    WHERE team_id = ? AND number = ?
                    LIMIT 1
                    """,
                    (team_id, number),
                ).fetchone()
                if duplicate_number is not None:
                    raise ValueError(
                        "This jersey number is already assigned in this team."
                    )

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


def update_player(
    player_id: int,
    name: str,
    number: int | None,
    position: str,
    db_name: str = DEFAULT_DB_NAME,
) -> None:
    """Update a player's name, shirt number, and position."""
    with _connection(db_name) as connection:
        player = connection.execute(
            "SELECT team_id FROM players WHERE id = ?", (player_id,)
        ).fetchone()
        if player is None:
            raise ValueError(f"Player not found: {player_id}")

        team_id = player["team_id"]
        duplicate_name = connection.execute(
            """
            SELECT 1
            FROM players
            WHERE team_id = ? AND id != ?
              AND LOWER(TRIM(name)) = LOWER(TRIM(?))
            LIMIT 1
            """,
            (team_id, player_id, name),
        ).fetchone()
        if duplicate_name is not None:
            raise ValueError("A player with this name already exists in this team.")

        if number is not None:
            duplicate_number = connection.execute(
                """
                SELECT 1
                FROM players
                WHERE team_id = ? AND id != ? AND number = ?
                LIMIT 1
                """,
                (team_id, player_id, number),
            ).fetchone()
            if duplicate_number is not None:
                raise ValueError(
                    "This jersey number is already assigned in this team."
                )

        cursor = connection.execute(
            """
            UPDATE players
            SET name = ?, number = ?, position = ?
            WHERE id = ?
            """,
            (name, number, position, player_id),
        )
        if cursor.rowcount == 0:
            raise ValueError(f"Player not found: {player_id}")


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


def calculate_standings(
    db_name: str = DEFAULT_DB_NAME,
    through_round: int | None = None,
) -> list[dict[str, Any]]:
    """Calculate standings from played matches through the selected round."""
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
        if through_round is None:
            matches = connection.execute(
                """
                SELECT home_team_id, away_team_id, home_goals, away_goals
                FROM matches
                WHERE is_played = 1
                """
            ).fetchall()
        else:
            matches = connection.execute(
                """
                SELECT home_team_id, away_team_id, home_goals, away_goals
                FROM matches
                WHERE is_played = 1 AND round_number <= ?
                """,
                (through_round,),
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
