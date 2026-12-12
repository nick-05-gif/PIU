"""Tactical formation selector and custom-painted football pitch."""

import sqlite3
import unicodedata
from collections import Counter
from dataclasses import dataclass
from typing import Any

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPaintEvent, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from .. import models


@dataclass(frozen=True)
class FormationSlot:
    """A player's position on the pitch and the role expected there."""

    role: str
    x: float
    y: float


@dataclass(frozen=True)
class LineupEntry:
    """A formation slot and its assigned player, if one is available."""

    slot: FormationSlot
    player: dict[str, Any] | None


_FORMATIONS = {
    "4-3-3": (
        FormationSlot("GK", 0.50, 0.14),
        FormationSlot("RB", 0.12, 0.30),
        FormationSlot("CB", 0.37, 0.30),
        FormationSlot("CB", 0.63, 0.30),
        FormationSlot("LB", 0.88, 0.30),
        FormationSlot("CDM", 0.50, 0.51),
        FormationSlot("CM", 0.32, 0.51),
        FormationSlot("CM", 0.68, 0.51),
        FormationSlot("RW", 0.14, 0.78),
        FormationSlot("ST", 0.50, 0.82),
        FormationSlot("LW", 0.86, 0.78),
    ),
    "4-4-2": (
        FormationSlot("GK", 0.50, 0.14),
        FormationSlot("RB", 0.12, 0.30),
        FormationSlot("CB", 0.37, 0.30),
        FormationSlot("CB", 0.63, 0.30),
        FormationSlot("LB", 0.88, 0.30),
        FormationSlot("LM", 0.12, 0.51),
        FormationSlot("CM", 0.37, 0.51),
        FormationSlot("CM", 0.63, 0.51),
        FormationSlot("RM", 0.88, 0.51),
        FormationSlot("ST", 0.38, 0.78),
        FormationSlot("ST", 0.62, 0.78),
    ),
    "3-5-2": (
        FormationSlot("GK", 0.50, 0.14),
        FormationSlot("CB", 0.23, 0.30),
        FormationSlot("CB", 0.50, 0.30),
        FormationSlot("CB", 0.77, 0.30),
        FormationSlot("LM", 0.10, 0.50),
        FormationSlot("CM", 0.30, 0.50),
        FormationSlot("CDM", 0.50, 0.50),
        FormationSlot("CM", 0.70, 0.50),
        FormationSlot("RM", 0.90, 0.50),
        FormationSlot("ST", 0.38, 0.78),
        FormationSlot("ST", 0.62, 0.78),
    ),
}

_DEFENDER_ROLES = {"CB", "RB", "LB"}
_MIDFIELD_ROLES = {"CDM", "CM", "CAM"}
_WIDE_ROLES = {"RW", "LW"}
_ATTACK_ROLES = {"ST", "RW", "LW"}


def _player_role(position: object) -> str | None:
    text = unicodedata.normalize("NFKD", str(position or ""))
    text = text.encode("ascii", "ignore").decode("ascii").casefold()
    text = " ".join("".join(c if c.isalnum() else " " for c in text).split())
    words = set(text.split())

    aliases = (
        ("GK", {"gk", "por"}, ("goalkeeper", "goalie", "portero", "arquero")),
        (
            "RB",
            {"rb", "ld"},
            ("right back", "lateral derecho", "defensa derecho"),
        ),
        (
            "LB",
            {"lb", "li"},
            ("left back", "lateral izquierdo", "defensa izquierdo"),
        ),
        (
            "CB",
            {"cb", "dfc"},
            ("center back", "centre back", "defensa central", "central defender"),
        ),
        (
            "CDM",
            {"cdm", "mcd"},
            ("defensive midfielder", "mediocentro defensivo"),
        ),
        (
            "CAM",
            {"cam", "mco"},
            ("attacking midfielder", "mediapunta"),
        ),
        (
            "CM",
            {"cm", "mc"},
            ("central midfielder", "mediocentro"),
        ),
        (
            "RW",
            {"rw", "ed"},
            ("right winger", "extremo derecho"),
        ),
        (
            "LW",
            {"lw", "ei"},
            ("left winger", "extremo izquierdo"),
        ),
        (
            "ST",
            {"st", "dc"},
            ("striker", "centre forward", "center forward", "delantero"),
        ),
    )
    for role, abbreviations, phrases in aliases:
        if words.intersection(abbreviations) or any(
            phrase in text for phrase in phrases
        ):
            return role
    return None


def _slot_accepts(slot_role: str, player_role: str) -> bool:
    if slot_role == player_role:
        return True
    if slot_role in _DEFENDER_ROLES:
        return player_role in _DEFENDER_ROLES
    if slot_role in {"CDM", "CM", "CAM", "LM", "RM"}:
        return player_role in _MIDFIELD_ROLES | _WIDE_ROLES
    if slot_role in _ATTACK_ROLES:
        return player_role in _ATTACK_ROLES
    return False


def _slot_score(slot_role: str, player_role: str) -> int:
    if slot_role == player_role:
        return 0
    if slot_role == "LM":
        if player_role == "LW":
            return 1
        return 2 if player_role in _MIDFIELD_ROLES else 3
    if slot_role == "RM":
        if player_role == "RW":
            return 1
        return 2 if player_role in _MIDFIELD_ROLES else 3
    if slot_role in _MIDFIELD_ROLES:
        return 1 if player_role in _MIDFIELD_ROLES else 2
    if slot_role == "RB":
        return 1 if player_role == "CB" else 2
    if slot_role == "LB":
        return 1 if player_role == "CB" else 2
    if slot_role == "RW":
        return 1 if player_role == "LW" else 2
    if slot_role == "LW":
        return 1 if player_role == "RW" else 2
    if slot_role in _DEFENDER_ROLES:
        return 1
    return 1


def assign_players_to_formation(
    players: list[dict[str, Any]], formation: str
) -> list[LineupEntry]:
    """Place available players in compatible slots without assigning anyone twice."""
    slots = _FORMATIONS[formation]
    available = [
        (player, _player_role(player.get("position")))
        for player in players
    ]
    lineup = []
    for slot in slots:
        candidates = [
            (index, player, role)
            for index, (player, role) in enumerate(available)
            if role is not None and _slot_accepts(slot.role, role)
        ]
        if not candidates:
            lineup.append(LineupEntry(slot, None))
            continue

        index, player, _role = min(
            candidates,
            key=lambda candidate: (
                _slot_score(slot.role, candidate[2]),
                candidate[0],
            ),
        )
        lineup.append(LineupEntry(slot, player))
        available.pop(index)

    def fallback_order(player: dict[str, Any]) -> tuple[int | float, str]:
        try:
            number = int(player.get("number"))
        except (TypeError, ValueError):
            number = float("inf")
        return number, str(player.get("name") or "").casefold()

    fallback_players = sorted(
        (player for player, _role in available),
        key=fallback_order,
    )
    for index, entry in enumerate(lineup):
        if entry.player is None and fallback_players:
            lineup[index] = LineupEntry(entry.slot, fallback_players.pop(0))

    return lineup


class PitchCanvas(QWidget):
    """Paint a football pitch, formation slots, and player shirt markers."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setMinimumSize(300, 400)
        self._lineup: list[LineupEntry] = []
        self._formation = "4-3-3"

    def set_lineup(self, formation: str, lineup: list[LineupEntry]) -> None:
        self._formation = formation
        self._lineup = lineup
        self.update()

    def paintEvent(self, event: QPaintEvent) -> None:
        painter = QPainter(self)
        painter.setClipRegion(event.region())
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        bounds = QRectF(self.rect()).adjusted(18, 18, -18, -18)
        if bounds.width() <= 0 or bounds.height() <= 0:
            painter.end()
            return

        field_width = bounds.width() * 0.82
        field_height = bounds.height() * 0.92
        field = QRectF(
            bounds.center().x() - field_width / 2,
            bounds.center().y() - field_height / 2,
            field_width,
            field_height,
        )

        self._draw_field(painter, field)
        self._draw_players(painter, field)
        painter.end()

    @staticmethod
    def _draw_field(painter: QPainter, field: QRectF) -> None:
        light_green = QColor("#31834d")
        dark_green = QColor("#287444")
        stripe_height = field.height() / 12
        painter.fillRect(field, dark_green)
        for stripe in range(12):
            if stripe % 2 == 0:
                painter.fillRect(
                    QRectF(
                        field.left(),
                        field.top() + stripe * stripe_height,
                        field.width(),
                        stripe_height,
                    ),
                    light_green,
                )

        line_width = max(1.4, field.width() * 0.005)
        painter.setPen(QPen(QColor("#f4f8f2"), line_width))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(field)

        def x(relative: float) -> float:
            return field.left() + relative * field.width()

        def y(relative: float) -> float:
            return field.top() + relative * field.height()

        painter.drawRect(QRectF(x(0.18), y(0.0), field.width() * 0.64, field.height() * 0.16))
        painter.drawRect(QRectF(x(0.37), y(0.0), field.width() * 0.26, field.height() * 0.065))
        painter.setBrush(QColor("#f4f8f2"))
        painter.drawEllipse(QPointF(x(0.5), y(0.115)), line_width * 1.15, line_width * 1.15)
        painter.setBrush(Qt.BrushStyle.NoBrush)

        goal = QRectF(x(0.39), y(-0.035), field.width() * 0.22, field.height() * 0.035)
        painter.fillRect(goal, QColor("#e2e8f0"))
        painter.setPen(QPen(QColor("#94a3b8"), max(1.0, line_width)))
        painter.drawRect(goal)
        for fraction in (1 / 3, 2 / 3):
            net_x = goal.left() + fraction * goal.width()
            painter.drawLine(
                QPointF(net_x, goal.top()),
                QPointF(net_x, goal.bottom()),
            )
        painter.drawLine(
            QPointF(goal.left(), goal.center().y()),
            QPointF(goal.right(), goal.center().y()),
        )

        center_y = y(0.61)
        painter.setPen(QPen(QColor("#f4f8f2"), line_width))
        painter.drawLine(QPointF(x(0.0), center_y), QPointF(x(1.0), center_y))
        circle_radius = field.width() * 0.105
        painter.drawEllipse(QPointF(x(0.5), center_y), circle_radius, circle_radius)

    def _draw_players(self, painter: QPainter, field: QRectF) -> None:
        if not self._lineup:
            return
        row_counts = Counter(round(entry.slot.y, 3) for entry in self._lineup)
        max_row_size = max(row_counts.values())
        label_width = min(115.0, field.width() * 0.98 / max_row_size)
        shirt_width = min(34.0, max(24.0, field.width() * 0.09))
        shirt_height = shirt_width * 0.92

        for entry in self._lineup:
            center = QPointF(
                field.left() + entry.slot.x * field.width(),
                field.top() + entry.slot.y * field.height(),
            )
            self._draw_shirt(
                painter,
                center,
                shirt_width,
                shirt_height,
                entry,
                label_width,
            )

    @staticmethod
    def _draw_shirt(
        painter: QPainter,
        center: QPointF,
        width: float,
        height: float,
        entry: LineupEntry,
        label_width: float,
    ) -> None:
        is_goalkeeper = entry.slot.role == "GK"
        shirt_color = QColor("#eabf35") if is_goalkeeper else QColor("#1674c8")
        half_width = width / 2
        half_height = height / 2

        shirt = QPainterPath()
        shirt.moveTo(center.x() - half_width * 0.55, center.y() - half_height * 0.40)
        shirt.lineTo(center.x() - half_width * 1.12, center.y() - half_height * 0.08)
        shirt.lineTo(center.x() - half_width * 0.86, center.y() + half_height * 0.40)
        shirt.lineTo(center.x() - half_width * 0.50, center.y() + half_height * 0.22)
        shirt.lineTo(center.x() - half_width * 0.48, center.y() + half_height)
        shirt.lineTo(center.x() + half_width * 0.48, center.y() + half_height)
        shirt.lineTo(center.x() + half_width * 0.50, center.y() + half_height * 0.22)
        shirt.lineTo(center.x() + half_width * 0.86, center.y() + half_height * 0.40)
        shirt.lineTo(center.x() + half_width * 1.12, center.y() - half_height * 0.08)
        shirt.lineTo(center.x() + half_width * 0.55, center.y() - half_height * 0.40)
        shirt.lineTo(center.x() + half_width * 0.28, center.y() - half_height * 0.22)
        shirt.lineTo(center.x() - half_width * 0.28, center.y() - half_height * 0.22)
        shirt.closeSubpath()

        painter.save()
        if entry.player is None:
            shirt_color.setAlpha(115)
            painter.setPen(QPen(QColor("#f8fafc"), 1.2, Qt.PenStyle.DashLine))
            painter.setOpacity(0.75)
        else:
            painter.setPen(QPen(shirt_color.darker(150), 1.0))
        painter.setBrush(shirt_color)
        painter.drawPath(shirt)
        if entry.player is not None:
            number = entry.player.get("number")
            number_text = str(number) if number not in (None, 0, "0") else "–"
        else:
            number_text = entry.slot.role

        number_font = QFont()
        number_font.setBold(True)
        number_font.setPointSizeF(8.5)
        painter.setFont(number_font)
        painter.setPen(QColor("#ffffff"))
        number_rect = QRectF(
            center.x() - half_width * 0.48,
            center.y() - half_height * 0.18,
            width * 0.48,
            height * 0.50,
        )
        painter.drawText(number_rect, Qt.AlignmentFlag.AlignCenter, number_text)

        label_rect = QRectF(
            center.x() - label_width / 2,
            center.y() + half_height + 3,
            label_width,
            24,
        )
        painter.setOpacity(1.0)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#7f1d1d") if entry.player else QColor("#334155"))
        painter.drawRoundedRect(label_rect, 3, 3)

        name_font = QFont()
        name_font.setBold(True)
        name_font.setPointSizeF(6.2)
        painter.setFont(name_font)
        painter.setPen(QColor("#ffffff"))
        if entry.player is None:
            label = f"VACANT {entry.slot.role}"
        else:
            label = str(entry.player.get("name") or "Player").upper()
        painter.drawText(
            label_rect.adjusted(3, 0, -3, 0),
            Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap,
            label,
        )
        painter.restore()


class PitchView(QWidget):
    """Choose a team and formation, then display its available starting lineup."""

    def __init__(
        self, db_name: str = "league_manager.db", parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self.db_name = db_name
        self._players: list[dict[str, Any]] = []
        self._lineup: list[LineupEntry] = []
        self._has_custom_subs = False
        self.team_selector = QComboBox()
        self.formation_selector = QComboBox()
        self.formation_selector.addItems(list(_FORMATIONS))
        self.formation_selector.currentTextChanged.connect(self._formation_changed)
        self.team_selector.currentIndexChanged.connect(self._load_selected_team)
        self.bench_selector = QComboBox()
        self.bench_selector.setMaxVisibleItems(12)
        self.starter_selector = QComboBox()
        self.starter_selector.setMaxVisibleItems(12)
        self.swap_button = QPushButton("Swap Player")
        self.swap_button.clicked.connect(self._swap_player)
        self.reset_lineup_button = QPushButton("Reset Lineup")
        self.reset_lineup_button.clicked.connect(self._reset_lineup)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 22, 28, 24)
        layout.setSpacing(12)
        title = QLabel("Tactical Pitch")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        controls_card = QFrame()
        controls_card.setObjectName("pitchControlsCard")
        controls_layout = QVBoxLayout(controls_card)
        controls_layout.setContentsMargins(14, 10, 14, 10)
        controls_layout.setSpacing(8)

        team_row = QHBoxLayout()
        team_row.addWidget(QLabel("Team:"))
        team_row.addWidget(self.team_selector, 1)
        team_row.addSpacing(12)
        team_row.addWidget(QLabel("Formation:"))
        team_row.addWidget(self.formation_selector)
        controls_layout.addLayout(team_row)

        substitution_row = QHBoxLayout()
        substitution_row.setSpacing(8)
        substitution_row.addWidget(QLabel("Substitute (Bench):"))
        substitution_row.addWidget(self.bench_selector, 1)
        substitution_row.addWidget(QLabel("Replace Starter:"))
        substitution_row.addWidget(self.starter_selector, 1)
        substitution_row.addWidget(self.swap_button)
        substitution_row.addWidget(self.reset_lineup_button)
        controls_layout.addLayout(substitution_row)
        layout.addWidget(controls_card)

        self.lineup_summary = QLabel("Starting XI Lineup (4-3-3)")
        self.lineup_summary.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lineup_summary.setStyleSheet("font-weight: 600; color: #475569;")
        layout.addWidget(self.lineup_summary)

        self.canvas = PitchCanvas()
        layout.addWidget(self.canvas, 1)
        self.refresh()

    def refresh(self) -> None:
        selected_team_id = self.team_selector.currentData()
        try:
            teams = models.get_all_teams(self.db_name)
        except sqlite3.Error as error:
            QMessageBox.warning(self, "Database Error", f"Could not load teams: {error}")
            return

        self.team_selector.blockSignals(True)
        self.team_selector.clear()
        for team in teams:
            self.team_selector.addItem(team["name"], team["id"])
        if teams:
            selected_index = next(
                (
                    index
                    for index, team in enumerate(teams)
                    if team["id"] == selected_team_id
                ),
                0,
            )
            self.team_selector.setCurrentIndex(selected_index)
        else:
            self.team_selector.addItem("No teams available", None)
        self.team_selector.blockSignals(False)
        self._load_selected_team()

    def _load_selected_team(self) -> None:
        team_id = self.team_selector.currentData()
        if team_id is None:
            self._players = []
            self._formation_changed(self.formation_selector.currentText())
            return
        try:
            self._players = models.get_players_by_team(int(team_id), self.db_name)
        except sqlite3.Error as error:
            QMessageBox.warning(
                self, "Database Error", f"Could not load players: {error}"
            )
            self._players = []
        self._formation_changed(self.formation_selector.currentText())

    def _formation_changed(self, formation: str) -> None:
        if formation not in _FORMATIONS:
            return
        self._lineup = assign_players_to_formation(self._players, formation)
        self._has_custom_subs = False
        self._refresh_lineup_display()

    def _swap_player(self) -> None:
        bench_player_id = self.bench_selector.currentData()
        starter_index = self.starter_selector.currentData()
        if not isinstance(bench_player_id, int) or not isinstance(starter_index, int):
            return
        if not 0 <= starter_index < len(self._lineup):
            return

        bench_player = next(
            (
                player
                for player in self._players
                if player.get("id") == bench_player_id
            ),
            None,
        )
        starter = self._lineup[starter_index]
        if bench_player is None:
            return

        self._lineup[starter_index] = LineupEntry(starter.slot, bench_player)
        self._has_custom_subs = True
        self._refresh_lineup_display()

    def _reset_lineup(self) -> None:
        self._formation_changed(self.formation_selector.currentText())

    def _refresh_lineup_display(self) -> None:
        formation = self.formation_selector.currentText()
        custom_suffix = " • Custom Subs" if self._has_custom_subs else ""
        self.lineup_summary.setText(
            f"Starting XI Lineup ({formation}){custom_suffix}"
        )
        self.canvas.set_lineup(formation, self._lineup)
        self._refresh_substitution_controls()

    def _refresh_substitution_controls(self) -> None:
        self.bench_selector.clear()
        self.starter_selector.clear()

        starters = list(enumerate(self._lineup))
        starter_ids = {
            entry.player["id"]
            for _, entry in starters
            if entry.player is not None
        }
        bench_players = (
            [
                player
                for player in self._players
                if player["id"] not in starter_ids
            ]
            if len(self._players) > 11
            else []
        )

        if bench_players:
            for player in bench_players:
                position = str(player.get("position") or "Unknown Position")
                self.bench_selector.addItem(
                    self._player_option_text(player, position),
                    player["id"],
                )
        else:
            self.bench_selector.addItem("No substitutes available", None)

        for index, entry in starters:
            if entry.player is None:
                self.starter_selector.addItem(
                    f"Vacant Slot ({entry.slot.role})",
                    index,
                )
            else:
                self.starter_selector.addItem(
                    self._player_option_text(entry.player, entry.slot.role),
                    index,
                )

        self.swap_button.setEnabled(bool(bench_players and starters))

    @staticmethod
    def _player_option_text(player: dict[str, Any], detail: str) -> str:
        number = player.get("number")
        number_text = str(number) if number is not None else "-"
        name = str(player.get("name") or "Player")
        return f"#{number_text} - {name} ({detail})"
