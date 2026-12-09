import csv
import json
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QAbstractItemView,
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
    """Vista de clasificación en tiempo real y exportación de datos."""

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
        title = QLabel("Clasificación general")
        title.setObjectName("pageTitle")
        subtitle = QLabel("Tabla actualizada automáticamente según puntos, diferencia de goles y goles a favor.")
        subtitle.setObjectName("pageSubtitle")
        header_box.addWidget(title)
        header_box.addWidget(subtitle)
        header_row.addLayout(header_box)

        header_row.addStretch()

        self.export_btn = QPushButton("Exportar tabla")
        self.export_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.export_btn.clicked.connect(self._export_standings)
        header_row.addWidget(self.export_btn)

        layout.addLayout(header_row)

        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 18, 18, 18)

        self.table = QTableWidget(0, 10)
        self.table.setHorizontalHeaderLabels(
            ["Pos", "Equipo", "PJ", "PG", "PE", "PP", "GF", "GC", "DG", "PTS"]
        )
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        for col in range(2, 10):
            header.setSectionResizeMode(col, QHeaderView.ResizeMode.ResizeToContents)

        card_layout.addWidget(self.table, 1)
        layout.addWidget(card, 1)

    def refresh(self):
        self.standings = models.calculate_standings(self.db_name)
        self.table.setRowCount(0)

        for idx, row in enumerate(self.standings):
            pos = idx + 1
            self.table.insertRow(idx)
            self.table.setRowHeight(idx, 42)

            team_name = row.get("team_name") or row.get("name", "")
            pos_label = "1 · Líder" if pos == 1 else str(pos)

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
                    font.setBold(True)
                    item.setFont(font)

                if pos == 1:
                    item.setBackground(QColor("#dcfce7"))
                    item.setForeground(QColor("#14532d"))

                self.table.setItem(idx, col_idx, item)

    def _export_standings(self):
        if not self.standings:
            QMessageBox.information(self, "Tabla vacía", "No hay datos en la clasificación para exportar.")
            return

        file_path, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Exportar clasificación",
            "clasificacion.csv",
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
            QMessageBox.warning(self, "Error al exportar", str(exc))
            return

        self._notify(f"Exportado correctamente: {path.name}", "success")

    def _rows_for_export(self):
        exported = []
        for idx, row in enumerate(self.standings, start=1):
            exported.append(
                {
                    "Posicion": idx,
                    "Equipo": row.get("team_name") or row.get("name", ""),
                    "PJ": row["PJ"],
                    "PG": row["PG"],
                    "PE": row["PE"],
                    "PP": row["PP"],
                    "GF": row["GF"],
                    "GC": row["GC"],
                    "DG": row["DG"],
                    "PTS": row["PTS"],
                }
            )
        return exported

    def _write_json(self, path: Path):
        data = self._rows_for_export()
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    def _write_csv(self, path: Path):
        rows = self._rows_for_export()
        fieldnames = ["Posicion", "Equipo", "PJ", "PG", "PE", "PP", "GF", "GC", "DG", "PTS"]
        with path.open("w", encoding="utf-8-sig", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)