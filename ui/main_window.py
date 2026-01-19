from PySide6.QtWidgets import (
    QMainWindow,
    QGraphicsView,
    QGraphicsScene,
    QGraphicsItem,
    QLineEdit,
    QWidget,
    QVBoxLayout,
)
from PySide6.QtGui import QPixmap
from PySide6.QtCore import QRectF, Qt
from services.youtube import extract_video_id, fetch_thumbnail

class VideoNode(QGraphicsItem):
    WIDTH = 120
    HEIGHT = 90
    SCALE = 1.5
    scaled_width = WIDTH * SCALE
    scaled_height = HEIGHT * SCALE

    def __init__(self, pixmap):
        super().__init__()

        self.pixmap = pixmap.scaled(
            VideoNode.scaled_width,
            VideoNode.scaled_height,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation,
        )

        self.setFlags(
            QGraphicsItem.ItemIsMovable |
            QGraphicsItem.ItemIsSelectable |
            QGraphicsItem.ItemSendsGeometryChanges
        )

    def boundingRect(self):
        return QRectF(0, 0, VideoNode.scaled_width, VideoNode.scaled_height)

    def paint(self, painter, option, widget=None):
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
        self.url_input.returnPressed.connect(self.add_video)

        layout = QVBoxLayout()
        layout.addWidget(self.url_input)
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
        node = VideoNode(pixmap)

        center = self.view.mapToScene(
            self.view.viewport().rect().center()
        )

        node.setPos(
                center.x() - node.scaled_width/2,
                center.y() - node.scaled_height/2,
        )

        self.scene.addItem(node)
        self.url_input.clear()