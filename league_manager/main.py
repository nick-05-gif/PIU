"""Application entry point."""

import sys

from PySide6.QtWidgets import QApplication

from .database import init_db
from .views.main_window import MainWindow


def main() -> int:
    connection = init_db()
    connection.close()
    application = QApplication(sys.argv)
    application.setApplicationName("Amateur League Manager")
    window = MainWindow()
    window.show()
    return application.exec()


if __name__ == "__main__":
    main()
