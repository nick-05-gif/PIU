"""Application entry point."""

import sys

from PySide6.QtWidgets import QApplication, QDialog

from .database import init_db
from .models import seed_initial_data
from .views.login_dialog import LoginDialog
from .views.main_window import MainWindow


def main() -> int:
    connection = init_db()
    connection.close()
    seed_initial_data()
    application = QApplication(sys.argv)
    application.setApplicationName("Amateur League Manager")
    login_dialog = LoginDialog()
    if login_dialog.exec() != QDialog.DialogCode.Accepted:
        return 0
    window = MainWindow(is_admin=login_dialog.is_admin)
    window.show()
    return application.exec()


if __name__ == "__main__":
    main()
