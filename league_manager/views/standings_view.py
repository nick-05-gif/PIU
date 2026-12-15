import csv
import json
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from league_manager import models
from league_manager.database import DEFAULT_DB_NAME


class StandingsView(QWidget):
    """Live league standings and data export screen."""

    def __init__(self, db_name: str = DEFAULT_DB_NAME):
        super().__init__()
        self.db_name = db_name
        self.standings = []
        self._build_ui()
        self.refresh()

    def _notify(self, message: str, kind: str = "success"):
        win = self.window()
        if hasattr(win, "notify"):
            win.notify(message, kind)

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 22, 28, 24)
        layout.setSpacing(16)

        header_row = QHBoxLayout()
        header_box = QVBoxLayout()
        header_box.setSpacing(2)
        title = QLabel("League Standings")
        title.setObjectName("pageTitle")
        subtitle = QLabel("Standings update automatically by points, goal difference, and goals scored.")
        subtitle.setObjectName("pageSubtitle")
        header_box.addWidget(title)
        header_box.addWidget(subtitle)
        header_row.addLayout(header_box)

        header_row.addStretch()

        round_lbl = QLabel("Standings at:")
        round_lbl.setStyleSheet("font-weight: 600; color: #475569;")
        header_row.addWidget(round_lbl)

        self.round_selector = QComboBox()
        self.round_selector.setMinimumWidth(150)
        self.round_selector.currentIndexChanged.connect(self.refresh)
        header_row.addWidget(self.round_selector)

        self.export_btn = QPushButton("Export Standings")
        self.export_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.export_btn.clicked.connect(self._export_standings)
        header_row.addWidget(self.export_btn)

        layout.addLayout(header_row)

        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 18, 18, 18)

        self.table = QTableWidget(0, 10)
        headers = ["Pos", "Team", "MP", "W", "D", "L", "GF", "GA", "GD", "PTS"]
        tooltips = [
            "Position",
            "Club",
            "Matches Played",
            "Wins",
            "Draws",
            "Losses",
            "Goals For",
            "Goals Against",
            "Goal Difference",
            "Points",
        ]
        self.table.setHorizontalHeaderLabels(headers)
        for column, tooltip in enumerate(tooltips):
            header_item = self.table.horizontalHeaderItem(column)
            if header_item is not None:
                header_item.setToolTip(tooltip)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(0, 104)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        for col in range(2, 10):
            header.setSectionResizeMode(col, QHeaderView.ResizeMode.Fixed)
            self.table.setColumnWidth(col, 52)

        card_layout.addWidget(self.table, 1)
        layout.addWidget(card, 1)

    def refresh(self):
        if hasattr(self, "round_selector"):
            current_round = self.round_selector.currentData()
            matches = models.get_all_matches(self.db_name)
            rounds = sorted({match["round_number"] for match in matches})

            self.round_selector.blockSignals(True)
            self.round_selector.clear()
            self.round_selector.addItem("All rounds", None)
            for round_num in rounds:
                self.round_selector.addItem(f"Round {round_num}", round_num)

            if current_round in rounds:
                self.round_selector.setCurrentIndex(rounds.index(current_round) + 1)
            else:
                self.round_selector.setCurrentIndex(0)
            self.round_selector.blockSignals(False)
            selected_round = self.round_selector.currentData()
        else:
            selected_round = None

        self.standings = models.calculate_standings(
            self.db_name,
            through_round=selected_round,
        )
        self.table.setRowCount(0)

        for idx, row in enumerate(self.standings):
            pos = idx + 1
            self.table.insertRow(idx)
            self.table.setRowHeight(idx, 42)

            team_name = row.get("team_name") or row.get("name", "")
            pos_label = "1 · Leader" if pos == 1 else str(pos)

            values = [
                pos_label,
                team_name,
                str(row["PJ"]),
                str(row["PG"]),
                str(row["PE"]),
                str(row["PP"]),
                str(row["GF"]),
                str(row["GC"]),
                str(row["DG"]),
                str(row["PTS"]),
            ]

            for col_idx, val in enumerate(values):
                item = QTableWidgetItem(val)
                if col_idx != 1:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                if col_idx in (0, 1, 9):
                    font = item.font()
                    if font.pointSize() <= 0:
                        font.setPointSize(10)
                    font.setBold(True)
                    item.setFont(font)

                if pos == 1:
                    item.setBackground(QColor("#dcfce7"))
                    item.setForeground(QColor("#14532d"))

                self.table.setItem(idx, col_idx, item)

    def _export_standings(self):
        if not self.standings:
            QMessageBox.information(
                self, "Empty Table", "There are no standings to export."
            )
            return

        file_path, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Export Standings",
            "standings.csv",
            "CSV (*.csv);;JSON (*.json)",
        )
        if not file_path:
            return

        path = Path(file_path)
        try:
            if path.suffix.lower() == ".json" or "JSON" in selected_filter:
                if path.suffix.lower() != ".json":
                    path = path.with_suffix(".json")
                self._write_json(path)
            else:
                if path.suffix.lower() != ".csv":
                    path = path.with_suffix(".csv")
                self._write_csv(path)
        except OSError as exc:
            QMessageBox.warning(self, "Export Error", str(exc))
            return

        self._notify(f"Exported successfully: {path.name}", "success")

    def _rows_for_export(self):
        exported = []
        for idx, row in enumerate(self.standings, start=1):
            exported.append(
                {
                    "Position": idx,
                    "Team": row.get("team_name") or row.get("name", ""),
                    "MP": row["PJ"],
                    "W": row["PG"],
                    "D": row["PE"],
                    "L": row["PP"],
                    "GF": row["GF"],
                    "GA": row["GC"],
                    "GD": row["DG"],
                    "PTS": row["PTS"],
                }
            )
        return exported

    def _write_json(self, path: Path):
        data = self._rows_for_export()
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    def _write_csv(self, path: Path):
        rows = self._rows_for_export()
        fieldnames = ["Position", "Team", "MP", "W", "D", "L", "GF", "GA", "GD", "PTS"]
        with path.open("w", encoding="utf-8-sig", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)