"""Team and player management screen."""

from typing import Any

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFormLayout,
    QComboBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from .. import models


class TeamsView(QWidget):
    """Manage teams and the players assigned to the selected team."""

    def __init__(
        self, db_name: str = "league_manager.db", parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self.db_name = db_name
        self.selected_team_id: int | None = None

        self.team_name_input = QLineEdit()
        self.team_name_input.setPlaceholderText("Nombre del equipo")
        self.team_city_input = QLineEdit()
        self.team_city_input.setPlaceholderText("Ciudad")
        self.player_name_input = QLineEdit()
        self.player_name_input.setPlaceholderText("Nombre del jugador")
        self.player_number_input = QSpinBox()
        self.player_number_input.setRange(0, 99)
        self.player_number_input.setSpecialValueText("Sin dorsal")
        self.player_position_input = QComboBox()
        self.player_position_input.addItems(
            [
                "Portero (POR)",
                "Defensa Central (DFC)",
                "Lateral Derecho (LD)",
                "Lateral Izquierdo (LI)",
                "Mediocentro Defensivo (MCD)",
                "Mediocentro (MC)",
                "Mediapunta (MCO)",
                "Extremo Derecho (ED)",
                "Extremo Izquierdo (EI)",
                "Delantero Centro (DC)",
            ]
        )

        self.teams_table = self._create_table(["ID", "Nombre", "Ciudad"])
        self.players_table = self._create_table(["ID", "Nombre", "Dorsal", "Posición"])

        self._build_ui()
        self._load_teams()

    def _build_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        title = QLabel("Equipos y jugadores")
        title.setObjectName("pageTitle")
        main_layout.addWidget(title)

        columns = QHBoxLayout()
        columns.addWidget(self._build_teams_section(), 1)
        columns.addWidget(self._build_players_section(), 1)
        main_layout.addLayout(columns)

    @staticmethod
    def _create_table(headers: list[str]) -> QTableWidget:
        table = QTableWidget(0, len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setAlternatingRowColors(True)
        table.verticalHeader().setVisible(False)
        table.horizontalHeader().setStretchLastSection(True)
        return table

    def _build_teams_section(self) -> QGroupBox:
        section = QGroupBox("Equipos")
        layout = QVBoxLayout(section)
        form = QFormLayout()
        form.addRow("Nombre:", self.team_name_input)
        form.addRow("Ciudad:", self.team_city_input)
        add_button = QPushButton("Añadir equipo")
        add_button.clicked.connect(self._add_team)
        form.addRow(add_button)
        layout.addLayout(form)
        layout.addWidget(self.teams_table)

        delete_button = QPushButton("Eliminar equipo seleccionado")
        delete_button.clicked.connect(self._delete_team)
        layout.addWidget(delete_button)
        self.teams_table.itemSelectionChanged.connect(self._team_selected)
        return section

    def _build_players_section(self) -> QGroupBox:
        section = QGroupBox("Jugadores del equipo seleccionado")
        layout = QVBoxLayout(section)
        self.selected_team_label = QLabel("Selecciona un equipo para ver sus jugadores.")
        self.selected_team_label.setObjectName("selectionHint")
        layout.addWidget(self.selected_team_label)

        form = QFormLayout()
        form.addRow("Nombre:", self.player_name_input)
        form.addRow("Dorsal:", self.player_number_input)
        form.addRow("Posición:", self.player_position_input)
        add_button = QPushButton("Añadir jugador")
        add_button.clicked.connect(self._add_player)
        form.addRow(add_button)
        layout.addLayout(form)
        layout.addWidget(self.players_table)

        delete_button = QPushButton("Eliminar jugador seleccionado")
        delete_button.clicked.connect(self._delete_player)
        layout.addWidget(delete_button)
        return section

    def _load_teams(self) -> None:
        try:
            teams = models.get_all_teams(self.db_name)
        except Exception as error:
            self._show_error(f"No se pudieron cargar los equipos: {error}")
            return
        self.teams_table.setRowCount(0)
        for team in teams:
            row = self.teams_table.rowCount()
            self.teams_table.insertRow(row)
            self._set_row(self.teams_table, row, [team["id"], team["name"], team["city"] or ""])

    def _team_selected(self) -> None:
        row = self.teams_table.currentRow()
        if row < 0:
            self.selected_team_id = None
            self.selected_team_label.setText("Selecciona un equipo para ver sus jugadores.")
            self.players_table.setRowCount(0)
            return
        self.selected_team_id = int(self.teams_table.item(row, 0).text())
        team_name = self.teams_table.item(row, 1).text()
        self.selected_team_label.setText(f"Jugadores de {team_name}")
        self._load_players()

    def _load_players(self) -> None:
        if self.selected_team_id is None:
            self.players_table.setRowCount(0)
            return
        try:
            players = models.get_players_by_team(self.selected_team_id, self.db_name)
        except Exception as error:
            self._show_error(f"No se pudieron cargar los jugadores: {error}")
            return
        self.players_table.setRowCount(0)
        for player in players:
            row = self.players_table.rowCount()
            self.players_table.insertRow(row)
            self._set_row(
                self.players_table,
                row,
                [player["id"], player["name"], player["number"] or "", player["position"] or ""],
            )

    @staticmethod
    def _set_row(table: QTableWidget, row: int, values: list[Any]) -> None:
        for column, value in enumerate(values):
            item = QTableWidgetItem(str(value))
            if column == 0:
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            table.setItem(row, column, item)

    def _add_team(self) -> None:
        name = self.team_name_input.text().strip()
        city = self.team_city_input.text().strip()
        if not name:
            self._show_error("Escribe el nombre del equipo.")
            return
        try:
            models.add_team(name, city or None, self.db_name)
        except ValueError:
            self._show_error("El nombre del equipo ya existe o no es válido.")
            return
        except Exception as error:
            self._show_error(f"No se pudo añadir el equipo: {error}")
            return
        self.team_name_input.clear()
        self.team_city_input.clear()
        self._load_teams()

    def _delete_team(self) -> None:
        row = self.teams_table.currentRow()
        if row < 0:
            self._show_error("Selecciona un equipo primero.")
            return
        team_id = int(self.teams_table.item(row, 0).text())
        try:
            models.delete_team(team_id, self.db_name)
        except ValueError as error:
            self._show_error(str(error))
            return
        except Exception as error:
            self._show_error(f"No se pudo eliminar el equipo: {error}")
            return
        self.selected_team_id = None
        self._load_teams()
        self._team_selected()

    def _add_player(self) -> None:
        if self.selected_team_id is None:
            self._show_error("Selecciona un equipo primero.")
            return
        name = self.player_name_input.text().strip()
        if not name:
            self._show_error("Escribe el nombre del jugador.")
            return
        number = self.player_number_input.value() or None
        position = self.player_position_input.currentText()
        try:
            models.add_player(
                self.selected_team_id, name, number, position, self.db_name
            )
        except ValueError as error:
            self._show_error(str(error))
            return
        except Exception as error:
            self._show_error(f"No se pudo añadir el jugador: {error}")
            return
        self.player_name_input.clear()
        self.player_number_input.setValue(0)
        self.player_position_input.setCurrentIndex(0)
        self._load_players()

    def _delete_player(self) -> None:
        row = self.players_table.currentRow()
        if row < 0:
            self._show_error("Selecciona un jugador primero.")
            return
        player_id = int(self.players_table.item(row, 0).text())
        try:
            models.delete_player(player_id, self.db_name)
        except ValueError as error:
            self._show_error(str(error))
            return
        except Exception as error:
            self._show_error(f"No se pudo eliminar el jugador: {error}")
            return
        self._load_players()

    def _show_error(self, message: str) -> None:
        QMessageBox.warning(self, "Amateur League Manager", message)
