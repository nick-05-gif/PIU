"""Role selection dialog shown before entering the league manager."""

from PySide6.QtWidgets import (
    QDialog,
    QFormLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)


class LoginDialog(QDialog):
    """Authenticate an administrator or continue with read-only guest access."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.is_admin = False
        self.setWindowTitle("Sign In — Amateur League Manager")
        self.setModal(True)
        self.setMinimumWidth(420)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 22, 26, 22)
        layout.setSpacing(14)

        title = QLabel("Amateur League Manager")
        title.setObjectName("loginTitle")
        layout.addWidget(title)

        subtitle = QLabel(
            "Sign in as administrator to manage teams, squads, and match results."
        )
        subtitle.setObjectName("loginSubtitle")
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)

        form = QFormLayout()
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter username")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.username_input.returnPressed.connect(self._login_as_admin)
        self.password_input.returnPressed.connect(self._login_as_admin)
        form.addRow("Username:", self.username_input)
        form.addRow("Password:", self.password_input)
        layout.addLayout(form)

        self.admin_login_button = QPushButton("Login as Administrator")
        self.admin_login_button.setDefault(True)
        self.admin_login_button.clicked.connect(self._login_as_admin)
        layout.addWidget(self.admin_login_button)

        self.guest_button = QPushButton("Continue as Guest")
        self.guest_button.setObjectName("guestButton")
        self.guest_button.clicked.connect(self._continue_as_guest)
        layout.addWidget(self.guest_button)

        self.setStyleSheet(
            """
            QDialog {
                background: #f4f6f8;
                color: #1f2933;
                font-size: 13px;
            }
            #loginTitle {
                color: #17212b;
                font-size: 21px;
                font-weight: 700;
            }
            #loginSubtitle {
                color: #64748b;
                padding-bottom: 4px;
            }
            QLineEdit {
                background: #ffffff;
                border: 1px solid #cbd5df;
                border-radius: 5px;
                padding: 8px;
            }
            QLineEdit:focus {
                border: 1px solid #2f80ed;
            }
            QPushButton {
                background: #2f80ed;
                border: none;
                border-radius: 5px;
                color: #ffffff;
                padding: 9px 14px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #1f6fd1;
            }
            #guestButton {
                background: #475569;
            }
            #guestButton:hover {
                background: #334155;
            }
            """
        )

    def _login_as_admin(self) -> None:
        if (
            self.username_input.text() != "admin123"
            or self.password_input.text() != "admin123"
        ):
            QMessageBox.warning(
                self, "Login Failed", "Invalid administrator credentials."
            )
            return
        self.is_admin = True
        self.accept()

    def _continue_as_guest(self) -> None:
        self.is_admin = False
        self.accept()
