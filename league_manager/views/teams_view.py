"""Team and player management screen."""

from typing import Any

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFormLayout,
    QComboBox,
    QFrame,
    QHeaderView,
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
from ..database import DEFAULT_DB_NAME


class TeamsView(QWidget):
    """Manage teams and the players assigned to the selected team."""

    def __init__(
        self,
        db_name: str = DEFAULT_DB_NAME,
        parent: QWidget | None = None,
        is_admin: bool = False,
    ) -> None:
        super().__init__(parent)
        self.db_name = db_name
        self.is_admin = is_admin
        self.selected_team_id: int | None = None
        self.selected_player_id: int | None = None

        self.team_name_input = QLineEdit()
        self.team_name_input.setPlaceholderText("Team name")
        self.team_city_input = QLineEdit()
        self.team_city_input.setPlaceholderText("City")
        self.player_name_input = QLineEdit()
        self.player_name_input.setPlaceholderText("Player name")
        self.player_number_input = QSpinBox()
        self.player_number_input.setRange(0, 99)
        self.player_number_input.setSpecialValueText("No number")
        self.player_position_input = QComboBox()
        self.player_position_input.addItems(
            [
                "Goalkeeper (GK)",
                "Center Back (CB)",
                "Right Back (RB)",
                "Left Back (LB)",
                "Defensive Midfielder (CDM)",
                "Central Midfielder (CM)",
                "Attacking Midfielder (CAM)",
                "Right Winger (RW)",
                "Left Winger (LW)",
                "Striker (ST)",
            ]
        )

        self.teams_table = self._create_table(["ID", "Name", "City"])
        self.players_table = self._create_table(["ID", "Name", "Number", "Position"])
        players_header = self.players_table.horizontalHeader()
        players_header.setStretchLastSection(False)
        players_header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        players_header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        players_header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        players_header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.players_table.setColumnWidth(3, 155)

        teams_header = self.teams_table.horizontalHeader()
        teams_header.setStretchLastSection(False)
        teams_header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        teams_header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        teams_header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.teams_table.setColumnWidth(2, 145)

        self._build_ui()
        self.set_admin_mode(is_admin)
        self._load_teams()

    def _build_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        title = QLabel("Teams & Players")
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

    def _build_teams_section(self) -> QFrame:
        section = QFrame()
        section.setObjectName("teamsCard")
        layout = QVBoxLayout(section)
        layout.setContentsMargins(16, 14, 16, 14)
        title = QLabel("Registered Teams")
        title.setObjectName("cardTitle")
        layout.addWidget(title)

        self.teams_form = QWidget()
        self.teams_form.setObjectName("teamsForm")
        form = QFormLayout(self.teams_form)
        form.addRow("Name:", self.team_name_input)
        form.addRow("City:", self.team_city_input)
        self.add_team_button = QPushButton("Add Team")
        self.add_team_button.clicked.connect(self._add_team)
        form.addRow(self.add_team_button)
        layout.addWidget(self.teams_form)
        layout.addWidget(self.teams_table)

        self.delete_team_button = QPushButton("Delete Selected Team")
        self.delete_team_button.clicked.connect(self._delete_team)
        layout.addWidget(self.delete_team_button)
        self.teams_table.itemSelectionChanged.connect(self._team_selected)
        return section

    def _build_players_section(self) -> QFrame:
        section = QFrame()
        section.setObjectName("playersCard")
        layout = QVBoxLayout(section)
        layout.setContentsMargins(16, 14, 16, 14)
        title = QLabel("Squad Roster")
        title.setObjectName("cardTitle")
        layout.addWidget(title)

        self.selected_team_label = QLabel("Select a team to view its squad.")
        self.selected_team_label.setObjectName("selectedTeamSummary")
        layout.addWidget(self.selected_team_label)

        self.players_form = QWidget()
        self.players_form.setObjectName("playersForm")
        form = QFormLayout(self.players_form)
        form.addRow("Name:", self.player_name_input)
        player_details = QHBoxLayout()
        player_details.addWidget(QLabel("Number:"))
        player_details.addWidget(self.player_number_input)
        player_details.addSpacing(8)
        player_details.addWidget(QLabel("Position:"))
        player_details.addWidget(self.player_position_input, 1)
        form.addRow(player_details)
        self.add_player_button = QPushButton("Add Player")
        self.add_player_button.clicked.connect(self._add_player)
        self.update_player_button = QPushButton("Update Selected Player")
        self.update_player_button.clicked.connect(self._update_player)
        player_actions = QHBoxLayout()
        player_actions.addWidget(self.add_player_button)
        player_actions.addWidget(self.update_player_button)
        form.addRow(player_actions)
        layout.addWidget(self.players_form)
        self.player_search_input = QLineEdit()
        self.player_search_input.setPlaceholderText(
            "Search player by name or position..."
        )
        self.player_search_input.textChanged.connect(self._filter_players)
        layout.addWidget(self.player_search_input)
        layout.addWidget(self.players_table)

        self.delete_player_button = QPushButton("Delete Selected Player")
        self.delete_player_button.clicked.connect(self._delete_player)
        layout.addWidget(self.delete_player_button)
        self.players_table.itemSelectionChanged.connect(self._player_selected)
        return section

    def set_admin_mode(self, is_admin: bool) -> None:
        self.is_admin = is_admin
        self.teams_table.setColumnHidden(0, not is_admin)
        self.players_table.setColumnHidden(0, not is_admin)
        self.teams_form.setVisible(is_admin)
        self.add_team_button.setVisible(is_admin)
        self.delete_team_button.setVisible(is_admin)
        self.players_form.setVisible(is_admin)
        self.add_player_button.setVisible(is_admin)
        self.update_player_button.setVisible(is_admin)
        self.delete_player_button.setVisible(is_admin)

    def _load_teams(self) -> None:
        try:
            teams = models.get_all_teams(self.db_name)
        except Exception as error:
            self._show_error(f"Could not load teams: {error}")
            return
        self.teams_table.setRowCount(0)
        for team in teams:
            row = self.teams_table.rowCount()
            self.teams_table.insertRow(row)
            self._set_row(self.teams_table, row, [team["id"], team["name"], team["city"] or ""])
        if teams and self.teams_table.currentRow() < 0:
            self.teams_table.selectRow(0)

    def _team_selected(self) -> None:
        row = self.teams_table.currentRow()
        if row < 0:
            self.selected_team_id = None
            self.selected_team_label.setText("Select a team to view its squad.")
            self.selected_player_id = None
            self._clear_player_form()
            self.players_table.setRowCount(0)
            return
        self.selected_team_id = int(self.teams_table.item(row, 0).text())
        self._load_players()

    def _load_players(self, selected_player_id: int | None = None) -> None:
        if self.selected_team_id is None:
            self.selected_player_id = None
            self._clear_player_form()
            self.players_table.setRowCount(0)
            return
        try:
            players = models.get_players_by_team(self.selected_team_id, self.db_name)
        except Exception as error:
            self._show_error(f"Could not load players: {error}")
            return
        team_name_item = self.teams_table.item(self.teams_table.currentRow(), 1)
        team_name = team_name_item.text() if team_name_item is not None else "Selected team"
        self.selected_team_label.setText(f"{team_name} • {len(players)} players")
        self.selected_player_id = None
        self._clear_player_form()
        self.players_table.setRowCount(0)
        selected_row = None
        for player in players:
            row = self.players_table.rowCount()
            self.players_table.insertRow(row)
            self._set_row(
                self.players_table,
                row,
                [
                    player["id"],
                    player["name"],
                    player["number"] or "",
                    self._english_position(player["position"]),
                ],
            )
            if player["id"] == selected_player_id:
                selected_row = row
        self._filter_players(self.player_search_input.text())
        if selected_row is not None and not self.players_table.isRowHidden(selected_row):
            self.players_table.selectRow(selected_row)

    def _player_selected(self) -> None:
        row = self.players_table.currentRow()
        if row < 0:
            self.selected_player_id = None
            self._clear_player_form()
            return

        player_id_item = self.players_table.item(row, 0)
        name_item = self.players_table.item(row, 1)
        number_item = self.players_table.item(row, 2)
        position_item = self.players_table.item(row, 3)
        if (
            player_id_item is None
            or name_item is None
            or number_item is None
            or position_item is None
        ):
            self.selected_player_id = None
            self._clear_player_form()
            return

        self.selected_player_id = int(player_id_item.text())
        self.player_name_input.setText(name_item.text())
        number_text = number_item.text()
        self.player_number_input.setValue(int(number_text) if number_text else 0)
        position_index = self.player_position_input.findText(position_item.text())
        self.player_position_input.setCurrentIndex(position_index)

    def _filter_players(self, query: str) -> None:
        normalized_query = query.strip().casefold()
        for row in range(self.players_table.rowCount()):
            name_item = self.players_table.item(row, 1)
            position_item = self.players_table.item(row, 3)
            name = name_item.text().casefold() if name_item is not None else ""
            position = (
                position_item.text().casefold() if position_item is not None else ""
            )
            matches = (
                not normalized_query
                or normalized_query in name
                or normalized_query in position
            )
            self.players_table.setRowHidden(row, not matches)

        current_row = self.players_table.currentRow()
        if current_row >= 0 and self.players_table.isRowHidden(current_row):
            self.players_table.setCurrentCell(-1, -1)

    def _clear_player_form(self) -> None:
        self.player_name_input.clear()
        self.player_number_input.setValue(0)
        self.player_position_input.setCurrentIndex(0)

    def _update_player(self) -> None:
        row = self.players_table.currentRow()
        if row < 0 or self.players_table.item(row, 0) is None:
            self._show_error("Select a player first.")
            return

        name = self.player_name_input.text().strip()
        if not name:
            self._show_error("Enter a player name.")
            return

        player_id = int(self.players_table.item(row, 0).text())
        number = self.player_number_input.value() or None
        position = self.player_position_input.currentText()
        try:
            models.update_player(
                player_id,
                name,
                number,
                position,
                self.db_name,
            )
        except ValueError as error:
            self._show_error(str(error))
            return
        except Exception as error:
            self._show_error(f"Could not update player: {error}")
            return

        self._load_players(selected_player_id=player_id)
        QMessageBox.information(
            self,
            "Player Updated",
            f"{name} has been updated successfully.",
        )

    @staticmethod
    def _english_position(position: str | None) -> str:
        legacy_positions = {
            "portero (por)": "Goalkeeper (GK)",
            "defensa central (dfc)": "Center Back (CB)",
            "lateral derecho (ld)": "Right Back (RB)",
            "lateral izquierdo (li)": "Left Back (LB)",
            "mediocentro defensivo (mcd)": "Defensive Midfielder (CDM)",
            "mediocentro (mc)": "Central Midfielder (CM)",
            "mediapunta (mco)": "Attacking Midfielder (CAM)",
            "extremo derecho (ed)": "Right Winger (RW)",
            "extremo izquierdo (ei)": "Left Winger (LW)",
            "delantero centro (dc)": "Striker (ST)",
        }
        value = position or ""
        return legacy_positions.get(value.casefold(), value)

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
            self._show_error("Enter a team name.")
            return
        try:
            models.add_team(name, city or None, self.db_name)
        except ValueError:
            self._show_error("The team name already exists or is invalid.")
            return
        except Exception as error:
            self._show_error(f"Could not add team: {error}")
            return
        self.team_name_input.clear()
        self.team_city_input.clear()
        self._load_teams()

    def _delete_team(self) -> None:
        row = self.teams_table.currentRow()
        if row < 0:
            self._show_error("Select a team first.")
            return
        team_id = int(self.teams_table.item(row, 0).text())
        team_name = self.teams_table.item(row, 1).text()
        reply = QMessageBox.question(
            self,
            "Confirm Team Deletion",
            f"Delete {team_name} and all its players? This action cannot be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return
        try:
            models.delete_team(team_id, self.db_name)
        except ValueError as error:
            self._show_error(str(error))
            return
        except Exception as error:
            self._show_error(f"Could not delete team: {error}")
            return
        self.selected_team_id = None
        self._load_teams()
        self._team_selected()

    def _add_player(self) -> None:
        if self.selected_team_id is None:
            self._show_error("Select a team first.")
            return
        name = self.player_name_input.text().strip()
        if not name:
            self._show_error("Enter a player name.")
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
            self._show_error(f"Could not add player: {error}")
            return
        self.player_name_input.clear()
        self.player_number_input.setValue(0)
        self.player_position_input.setCurrentIndex(0)
        self._load_players()

    def _delete_player(self) -> None:
        row = self.players_table.currentRow()
        if row < 0:
            self._show_error("Select a player first.")
            return
        player_id = int(self.players_table.item(row, 0).text())
        player_name = self.players_table.item(row, 1).text()
        reply = QMessageBox.question(
            self,
            "Confirm Player Deletion",
            f"Delete {player_name}? This action cannot be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return
        try:
            models.delete_player(player_id, self.db_name)
        except ValueError as error:
            self._show_error(str(error))
            return
        except Exception as error:
            self._show_error(f"Could not delete player: {error}")
            return
        self._load_players()

    def _show_error(self, message: str) -> None:
        QMessageBox.warning(self, "Amateur League Manager", message)
