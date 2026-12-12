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
        self.role_label.setObjectName("roleLabel")
        sidebar_layout.addWidget(self.role_label)
        self.logout_button = QPushButton("Switch User / Logout")
        self.logout_button.clicked.connect(self._switch_user)
        sidebar_layout.addWidget(self.logout_button)
        footer = QLabel("Amateur league management")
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
        dialog = LoginDialog(self)
        if dialog.exec():
            self.set_role(dialog.is_admin)

    def set_role(self, is_admin: bool) -> None:
        self.is_admin = is_admin
        self.teams_view.set_admin_mode(is_admin)
        self.matches_view.set_admin_mode(is_admin)
        self._update_role_label()

    def _update_role_label(self) -> None:
        role = "Administrator" if self.is_admin else "Guest (Read-Only)"
        self.role_label.setText(f"Mode: {role}")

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
        #roleLabel {
            color: #c3d0dc;
            font-weight: 600;
            padding: 8px 0;
        }
        QLabel#sidebar_footer {
            color: #94a3b8;
            font-size: 11px;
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
