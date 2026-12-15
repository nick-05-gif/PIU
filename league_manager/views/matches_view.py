from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from league_manager import models
from league_manager.database import DEFAULT_DB_NAME


class MatchesView(QWidget):
    """Round schedule and match score management screen."""

    def __init__(self, db_name: str = DEFAULT_DB_NAME, is_admin: bool = False):
        super().__init__()
        self.db_name = db_name
        self.is_admin = is_admin
        self._saved_state: dict[int, tuple[bool, int, int]] = {}
        self._build_ui()
        self.set_admin_mode(is_admin)
        self.refresh()

    def _notify(self, message: str, kind: str = "success"):
        win = self.window()
        if hasattr(win, "notify"):
            win.notify(message, kind)

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 22, 28, 24)
        layout.setSpacing(16)

        header_box = QVBoxLayout()
        header_box.setSpacing(2)
        title = QLabel("Matches & Rounds")
        title.setObjectName("pageTitle")
        subtitle = QLabel("View fixtures by round or record official match scores.")
        subtitle.setObjectName("pageSubtitle")
        header_box.addWidget(title)
        header_box.addWidget(subtitle)
        layout.addLayout(header_box)

        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 18, 18, 18)
        card_layout.setSpacing(14)

        controls = QHBoxLayout()
        self.generate_btn = QPushButton("Generate League Fixtures")
        self.generate_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.generate_btn.clicked.connect(self._generate_fixture)
        controls.addWidget(self.generate_btn)

        controls.addStretch()

        round_lbl = QLabel("Select Round:")
        round_lbl.setStyleSheet("font-weight: 600; color: #475569;")
        controls.addWidget(round_lbl)

        self.round_selector = QComboBox()
        self.round_selector.setMinimumWidth(160)
        self.round_selector.currentIndexChanged.connect(self._load_selected_round)
        controls.addWidget(self.round_selector)
        self.round_summary_label = QLabel("No rounds available")
        self.round_summary_label.setObjectName("roundSummary")
        self.round_summary_label.setStyleSheet(
            "background: transparent; color: #64748b; font-weight: 600;"
        )
        controls.addWidget(self.round_summary_label)

        card_layout.addLayout(controls)

        self.matches_table = QTableWidget(0, 6)
        self.matches_table.setHorizontalHeaderLabels(
            ["Home", "Away", "Home\nGoals", "Away\nGoals", "Status", "Action"]
        )
        self.matches_table.verticalHeader().setVisible(False)
        self.matches_table.setAlternatingRowColors(True)
        self.matches_table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.matches_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

        header = self.matches_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        self.matches_table.setColumnWidth(2, 70)
        self.matches_table.setColumnWidth(3, 70)
        self.matches_table.setColumnWidth(5, 120)

        card_layout.addWidget(self.matches_table, 1)
        layout.addWidget(card, 1)

    def set_admin_mode(self, is_admin: bool) -> None:
        self.is_admin = is_admin
        self.generate_btn.setVisible(is_admin)
        self.matches_table.setColumnHidden(5, not is_admin)
        self._load_selected_round()

    def refresh(self):
        current_round = self.round_selector.currentData()
        matches = models.get_all_matches(self.db_name)
        rounds = sorted({match["round_number"] for match in matches})

        self.round_selector.blockSignals(True)
        self.round_selector.clear()
        for round_num in rounds:
            self.round_selector.addItem(f"Round {round_num}", round_num)

        if current_round in rounds:
            self.round_selector.setCurrentIndex(rounds.index(current_round))
        self.round_selector.blockSignals(False)

        self._load_selected_round()

    def _load_selected_round(self):
        round_num = self.round_selector.currentData()
        self.matches_table.setRowCount(0)
        self._saved_state.clear()
        if round_num is None:
            self.round_summary_label.setText("No rounds available")
            return

        teams_map = {t["id"]: t["name"] for t in models.get_all_teams(self.db_name)}
        matches = models.get_matches_by_round(round_num, self.db_name)
        played_count = sum(bool(match["is_played"]) for match in matches)
        self.round_summary_label.setText(
            f"Round {round_num} • {played_count} / {len(matches)} Played"
        )

        for row_idx, match in enumerate(matches):
            self.matches_table.insertRow(row_idx)
            self.matches_table.setRowHeight(row_idx, 46)

            match_id = match["id"]
            is_played = bool(match["is_played"])
            saved_home = int(match["home_goals"] or 0)
            saved_away = int(match["away_goals"] or 0)
            self._saved_state[match_id] = (is_played, saved_home, saved_away)

            home_name = (
                match.get("home_team_name")
                or match.get("home_team")
                or teams_map.get(match.get("home_team_id"), "Home")
            )
            away_name = (
                match.get("away_team_name")
                or match.get("away_team")
                or teams_map.get(match.get("away_team_id"), "Away")
            )

            home_item = QTableWidgetItem(home_name)
            away_item = QTableWidgetItem(away_name)
            font = home_item.font()
            if font.pointSize() <= 0:
                font.setPointSize(10)
            font.setBold(True)
            home_item.setFont(font)
            away_item.setFont(font)

            self.matches_table.setItem(row_idx, 0, home_item)
            self.matches_table.setItem(row_idx, 1, away_item)

            if self.is_admin:
                home_score = QSpinBox()
                home_score.setRange(0, 99)
                home_score.setAlignment(Qt.AlignmentFlag.AlignCenter)
                home_score.setValue(saved_home)

                away_score = QSpinBox()
                away_score.setRange(0, 99)
                away_score.setAlignment(Qt.AlignmentFlag.AlignCenter)
                away_score.setValue(saved_away)

                save_btn = QPushButton()
                save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                self._sync_save_button(save_btn, is_played, is_dirty=not is_played)
                home_score.valueChanged.connect(
                    lambda _val, m_id=match_id, r=row_idx: self._on_score_edited(m_id, r)
                )
                away_score.valueChanged.connect(
                    lambda _val, m_id=match_id, r=row_idx: self._on_score_edited(m_id, r)
                )
                save_btn.clicked.connect(
                    lambda checked=False, m_id=match_id, r=row_idx: self._save_score(m_id, r)
                )
                self.matches_table.setCellWidget(row_idx, 2, home_score)
                self.matches_table.setCellWidget(row_idx, 3, away_score)
                self.matches_table.setCellWidget(row_idx, 5, save_btn)
            else:
                home_label = self._score_label(
                    str(saved_home) if is_played else "-"
                )
                away_label = self._score_label(
                    str(saved_away) if is_played else "-"
                )
                self.matches_table.setCellWidget(row_idx, 2, home_label)
                self.matches_table.setCellWidget(row_idx, 3, away_label)

            status_item = QTableWidgetItem()
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self._style_status_item(status_item, is_played)
            self.matches_table.setItem(row_idx, 4, status_item)

    @staticmethod
    def _score_label(score: str) -> QLabel:
        label = QLabel(score)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = label.font()
        if font.pointSize() <= 0:
            font.setPointSize(10)
        font.setBold(True)
        label.setFont(font)
        return label

    def _style_status_item(self, item: QTableWidgetItem, is_played: bool):
        font = item.font()
        if font.pointSize() <= 0:
            font.setPointSize(10)
        font.setBold(True)
        item.setFont(font)
        if is_played:
            item.setText("● Finished")
            item.setForeground(QColor("#15803d"))
        else:
            item.setText("○ Pending")
            item.setForeground(QColor("#b45309"))

    def _sync_save_button(self, btn: QPushButton, is_played: bool, is_dirty: bool):
        if is_played and not is_dirty:
            btn.setText("Saved ✓")
            btn.setEnabled(False)
            btn.setProperty("saved", "true")
        else:
            btn.setText("Save Result")
            btn.setEnabled(True)
            btn.setProperty("saved", "false")

        btn.style().unpolish(btn)
        btn.style().polish(btn)

    def _on_score_edited(self, match_id: int, row: int):
        home_spin = self.matches_table.cellWidget(row, 2)
        away_spin = self.matches_table.cellWidget(row, 3)
        save_btn = self.matches_table.cellWidget(row, 5)
        if not isinstance(home_spin, QSpinBox) or not isinstance(away_spin, QSpinBox):
            return
        if not isinstance(save_btn, QPushButton):
            return

        is_played, saved_h, saved_a = self._saved_state.get(match_id, (False, 0, 0))
        is_dirty = (home_spin.value() != saved_h) or (away_spin.value() != saved_a)
        self._sync_save_button(save_btn, is_played, is_dirty=is_dirty)

    def _save_score(self, match_id: int, row: int):
        home_spin = self.matches_table.cellWidget(row, 2)
        away_spin = self.matches_table.cellWidget(row, 3)
        save_btn = self.matches_table.cellWidget(row, 5)
        if not isinstance(home_spin, QSpinBox) or not isinstance(away_spin, QSpinBox):
            return

        h_val = home_spin.value()
        a_val = away_spin.value()

        try:
            models.update_match_score(match_id, h_val, a_val, self.db_name)
        except ValueError as exc:
            QMessageBox.warning(self, "Save Error", str(exc))
            return

        self._saved_state[match_id] = (True, h_val, a_val)

        status_item = self.matches_table.item(row, 4)
        if status_item is not None:
            self._style_status_item(status_item, is_played=True)

        if isinstance(save_btn, QPushButton):
            self._sync_save_button(save_btn, is_played=True, is_dirty=False)

        home_name = self.matches_table.item(row, 0).text()
        away_name = self.matches_table.item(row, 1).text()
        self._notify(f"Score updated: {home_name} {h_val} - {a_val} {away_name}", "success")
        win = self.window()
        if hasattr(win, "standings_view"):
            win.standings_view.refresh()

    def _generate_fixture(self):
        teams = models.get_all_teams(self.db_name)
        if len(teams) < 2:
            QMessageBox.warning(
                self,
                "Not Enough Teams",
                "At least 2 registered teams are required to generate a schedule.",
            )
            return

        existing = models.get_all_matches(self.db_name)
        if existing:
            reply = QMessageBox.question(
                self,
                "Existing Schedule",
                (
                    "Matches already exist. Do you want to delete the current "
                    "schedule and generate a new one?"
                ),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if reply != QMessageBox.StandardButton.Yes:
                return
            try:
                models.delete_all_matches(self.db_name)
            except Exception as exc:
                QMessageBox.warning(self, "Error", f"Could not reset the schedule: {exc}")
                return

        team_ids = [team["id"] for team in teams]
        if len(team_ids) % 2 == 1:
            team_ids.append(None)

        num_teams = len(team_ids)
        num_rounds = num_teams - 1
        half = num_teams // 2
        rotation = list(team_ids)

        for round_num in range(1, num_rounds + 1):
            for idx in range(half):
                home_id = rotation[idx]
                away_id = rotation[num_teams - 1 - idx]
                if home_id is not None and away_id is not None:
                    models.create_match(round_num, home_id, away_id, self.db_name)
            rotation = [rotation[0]] + [rotation[-1]] + rotation[1:-1]

        self.refresh()
        win = self.window()
        if hasattr(win, "standings_view"):
            win.standings_view.refresh()
        self._notify(f"Schedule generated ({num_rounds} rounds)", "success")