"""Main application window and navigation."""

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from ..database import DEFAULT_DB_NAME
from .login_dialog import LoginDialog
from .matches_view import MatchesView
from .pitch_view import PitchView
from .standings_view import StandingsView
from .teams_view import TeamsView


class MainWindow(QMainWindow):
    """Application shell with sidebar navigation."""

    def __init__(
        self, db_name: str = DEFAULT_DB_NAME, is_admin: bool = False
    ) -> None:
        super().__init__()
        self.db_name = db_name
        self.is_admin = is_admin
        self.setWindowTitle("Amateur League Manager")
        self.resize(1000, 650)
        self._build_ui()
        self._center_on_screen()

    def _build_ui(self) -> None:
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(235)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(18, 24, 18, 18)
        brand = QLabel("AMATEUR\nLEAGUE MANAGER")
        brand.setObjectName("brand")
        sidebar_layout.addWidget(brand)
        sidebar_layout.addSpacing(28)

        self.navigation = QListWidget()
        self.navigation.setObjectName("navigation")
        for label in (
            "Teams & Players",
            "Matches",
            "Standings",
            "Tactical Pitch",
        ):
            item = QListWidgetItem(label)
            item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter)
            item.setSizeHint(QSize(1, 42))
            self.navigation.addItem(item)
        self.navigation.setSpacing(0)
        self.navigation.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.navigation.setFixedHeight(180)
        self.navigation.setCurrentRow(0)
        sidebar_layout.addWidget(self.navigation)
        sidebar_layout.addStretch()
        self.role_label = QLabel()
        self.role_label.setObjectName("roleBadge")
        sidebar_layout.addWidget(self.role_label)
        self.logout_button = QPushButton()
        self.logout_button.setObjectName("sessionButton")
        self.logout_button.clicked.connect(self._switch_user)
        sidebar_layout.addWidget(self.logout_button)
        footer = QLabel("LaLiga Edition • Desktop Suite")
        footer.setObjectName("sidebar_footer")
        sidebar_layout.addWidget(footer)

        self.pages = QStackedWidget()
        self.teams_view = TeamsView(self.db_name, is_admin=self.is_admin)
        self.pages.addWidget(self.teams_view)
        self.matches_view = MatchesView(self.db_name, is_admin=self.is_admin)
        self.standings_view = StandingsView(self.db_name)
        self.pitch_view = PitchView(self.db_name)
        self.pages.addWidget(self.matches_view)
        self.pages.addWidget(self.standings_view)
        self.pages.addWidget(self.pitch_view)
        self.navigation.currentRowChanged.connect(self._change_page)
        self._update_role_label()

        layout.addWidget(sidebar)
        layout.addWidget(self.pages, 1)
        self.setCentralWidget(container)
        self.setStyleSheet(self._stylesheet())

    def _change_page(self, index: int) -> None:
        self.pages.setCurrentIndex(index)
        if index == 1:
            self.matches_view.refresh()
        elif index == 2:
            self.standings_view.refresh()
        elif index == 3:
            self.pitch_view.refresh()

    def _switch_user(self) -> None:
        if self.is_admin:
            self.set_admin_mode(False)
            return

        dialog = LoginDialog(self)
        if dialog.exec() and dialog.is_admin:
            self.set_admin_mode(True)

    def set_admin_mode(self, is_admin: bool) -> None:
        self.is_admin = is_admin
        self.teams_view.set_admin_mode(is_admin)
        self.matches_view.set_admin_mode(is_admin)
        self._update_role_label()

    def set_role(self, is_admin: bool) -> None:
        self.set_admin_mode(is_admin)

    def _update_role_label(self) -> None:
        role = "admin" if self.is_admin else "guest"
        self.role_label.setText("● Administrator" if self.is_admin else "● Guest")
        self.role_label.setProperty("role", role)
        self.logout_button.setText("Logout" if self.is_admin else "Admin Login")
        self.logout_button.setProperty("role", role)
        self.role_label.style().unpolish(self.role_label)
        self.role_label.style().polish(self.role_label)
        self.logout_button.style().unpolish(self.logout_button)
        self.logout_button.style().polish(self.logout_button)

    def _center_on_screen(self) -> None:
        screen = self.screen()
        if screen is None:
            return
        available = screen.availableGeometry()
        frame = self.frameGeometry()
        frame.moveCenter(available.center())
        self.move(frame.topLeft())

    @staticmethod
    def _stylesheet() -> str:
        return """
        QMainWindow, QWidget {
            background: #f4f6f8;
            color: #1f2933;
            font-size: 13px;
        }
        #sidebar {
            background: #17212b;
        }
        #sidebar QLabel {
            background: transparent;
        }
        #brand {
            color: #ffffff;
            font-size: 18px;
            font-weight: 700;
            letter-spacing: 1px;
        }
        QLabel#roleBadge {
            color: #cbd5e1;
            background: #243444;
            border: 1px solid #334155;
            border-radius: 12px;
            font-weight: 600;
            padding: 7px 10px;
        }
        QLabel#roleBadge[role="admin"] {
            color: #a7f3d0;
            background: #064e3b;
            border-color: #047857;
        }
        QPushButton#sessionButton[role="admin"] {
            background: #3f2930;
            color: #fecaca;
            border: 1px solid #7f1d1d;
        }
        QPushButton#sessionButton[role="admin"]:hover {
            background: #512d35;
        }
        QLabel#sidebar_footer {
            color: #94a3b8;
            font-size: 11px;
        }
        QFrame#card, QFrame#teamsCard, QFrame#playersCard,
        QFrame#pitchControlsCard {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 10px;
        }
        QLabel#cardTitle, QLabel#selectedTeamSummary, QLabel#roundSummary,
        QFrame#teamsCard QLabel, QFrame#playersCard QLabel,
        QFrame#pitchControlsCard QLabel {
            background: transparent;
        }
        QLabel#cardTitle {
            color: #17212b;
            font-size: 15px;
            font-weight: 700;
        }
        QLabel#selectedTeamSummary {
            color: #64748b;
        }
        QWidget#teamsForm, QWidget#playersForm {
            background: transparent;
        }
        #navigation {
            background: transparent;
            border: none;
            color: #c3d0dc;
            outline: none;
        }
        #navigation::item {
            padding: 8px 12px;
            border-radius: 6px;
            margin: 2px 0;
        }
        #navigation::item:selected {
            background: #2f80ed;
            color: #ffffff;
        }
        #navigation::item:hover:!selected {
            background: #243444;
        }
        #pageTitle {
            color: #17212b;
            font-size: 24px;
            font-weight: 700;
            padding: 18px 0 8px;
        }
        QGroupBox {
            background: #ffffff;
            border: 1px solid #dfe5eb;
            border-radius: 8px;
            margin-top: 12px;
            padding: 18px 12px 12px;
            font-weight: 700;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 12px;
            padding: 0 5px;
        }
        QLineEdit, QSpinBox, QComboBox {
            background: #ffffff;
            border: 1px solid #cbd5df;
            border-radius: 5px;
            padding: 7px;
        }
        QLineEdit:focus, QSpinBox:focus, QComboBox:focus {
            border: 1px solid #2f80ed;
        }
        QPushButton {
            background: #2f80ed;
            border: none;
            border-radius: 5px;
            color: #ffffff;
            padding: 8px 14px;
            font-weight: 600;
        }
        QPushButton:hover {
            background: #1f6fd1;
        }
        QPushButton[saved="true"], QPushButton[saved="true"]:disabled {
            background: #dcfce7;
            color: #166534;
            border: 1px solid #bbf7d0;
        }
        QTableWidget {
            background: #ffffff;
            border: 1px solid #dfe5eb;
            gridline-color: #edf0f2;
            selection-background-color: #dcecff;
            selection-color: #17212b;
        }
        QHeaderView::section {
            background: #eef2f5;
            border: none;
            padding: 8px;
            font-weight: 700;
        }
        #selectionHint {
            color: #687786;
            font-style: italic;
        }
        """
