"""main.py - start the application:  python main.py"""
import sys

from PyQt6.QtWidgets import QApplication

from database import Database
from gui import MainWindow


def main():
    app = QApplication(sys.argv)
    db = Database("topup.db")
    window = MainWindow(db)
    window.show()
    code = app.exec()
    db.close()
    sys.exit(code)


if __name__ == "__main__":
    main()
