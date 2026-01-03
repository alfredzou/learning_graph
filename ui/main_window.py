from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QGraphicsView,
    QGraphicsScene,
    QGraphicsItem,
    QLineEdit,
    QPushButton,
    QWidget,
    QVBoxLayout,
)
from PySide6.QtGui import QPixmap, QPainter
from PySide6.QtCore import QRectF, Qt

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("YouTube Graph — Learning Version")

        # UI setup
        self.scene = QGraphicsScene()
        self.view = QGraphicsView(self.scene)

        # YouTube URL input
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("Paste YouTube URL")

        self.add_button = QPushButton("Add video")

        layout = QVBoxLayout()
        layout.addWidget(self.url_input)
        layout.addWidget(self.add_button)
        layout.addWidget(self.view)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)