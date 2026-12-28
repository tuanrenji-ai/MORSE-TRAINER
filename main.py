import sys
from PySide6.QtWidgets import QApplication
from morse_trainer.ui import MainWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("MORSE TRAINER")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
