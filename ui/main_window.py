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
from services.youtube import extract_video_id, fetch_thumbnail

class VideoNode(QGraphicsItem):
    WIDTH = 120
    HEIGHT = 90

    def __init__(self, pixmap: QPixmap, video_id: str):
        super().__init__()
        self.video_id = video_id

        self.pixmap = pixmap.scaled(
            self.WIDTH,
            self.HEIGHT,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation,
        )

        # These flags are critical
        self.setFlags(
            QGraphicsItem.ItemIsMovable |
            QGraphicsItem.ItemIsSelectable |
            QGraphicsItem.ItemSendsGeometryChanges
        )

    def boundingRect(self) -> QRectF:
        return QRectF(0, 0, self.WIDTH, self.HEIGHT)

    def paint(self, painter: QPainter, option, widget=None):
        painter.drawPixmap(0, 0, self.pixmap)
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("YouTube Graph — Learning Version")
        self.placeholder_pixmap = QPixmap(120, 90)

        # UI setup
        self.scene = QGraphicsScene()
        self.view = QGraphicsView(self.scene)

        # YouTube URL input
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("Paste YouTube URL")

        self.add_button = QPushButton("Add video")
        self.add_button.clicked.connect(self.add_video)

        layout = QVBoxLayout()
        layout.addWidget(self.url_input)
        layout.addWidget(self.add_button)
        layout.addWidget(self.view)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def add_video(self):
        url = self.url_input.text().strip()
        if not url:
            return None

        video_id = extract_video_id(url)

        pixmap = fetch_thumbnail(video_id, self.placeholder_pixmap)
        node = VideoNode(pixmap, video_id)

        node.setPos(0, 0)

        self.scene.addItem(node)
        self.url_input.clear()