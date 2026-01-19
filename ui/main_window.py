from PySide6.QtWidgets import (
    QMainWindow,
    QGraphicsView,
    QGraphicsScene,
    QGraphicsItem,
    QLineEdit,
    QWidget,
    QVBoxLayout,
    QFileDialog,
)
from PySide6.QtGui import QPixmap, QColor, QAction, QKeySequence, QShortcut, QTransform
from PySide6.QtCore import QRectF, Qt
from services.youtube import extract_video_id, fetch_thumbnail
import json

class VideoNode(QGraphicsItem):
    WIDTH = 120
    HEIGHT = 90
    SCALE = 1.5
    scaled_width = WIDTH * SCALE
    scaled_height = HEIGHT * SCALE

    def __init__(self, pixmap, video_id):
        super().__init__()

        self.video_id = video_id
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

    def to_dict(self):
        return {"video_id": self.video_id, "x": self.pos().x(), "y": self.pos().y()}

    @classmethod
    def from_dict(cls, data, placeholder_pixmap):
        pixmap = fetch_thumbnail(data["video_id"], placeholder_pixmap)
        node = cls(pixmap, data["video_id"])
        node.setPos(
                    data["x"], 
                    data["y"],
        )
        return node
    
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("YouTube Graph — Learning Version")
        self.file_path = None
        self.placeholder_pixmap = QPixmap(120, 90)
        self.placeholder_pixmap.fill(QColor("#797272E7")) 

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

        # Menu bar
        menu = self.menuBar()
        file_menu = menu.addMenu("File")

        load_action = QAction("Open", self)
        load_action.triggered.connect(self.load_scene)
        file_menu.addAction(load_action)
        QShortcut(QKeySequence("Ctrl+O"), self, activated=self.load_scene)

        save_action = QAction("Save", self)
        save_action.triggered.connect(self.smart_save)
        file_menu.addAction(save_action)
        QShortcut(QKeySequence("Ctrl+S"), self, activated=self.smart_save)

        save_as_action = QAction("Save As", self)
        save_as_action.triggered.connect(self.save_as_scene)
        file_menu.addAction(save_as_action)
        QShortcut(QKeySequence("Ctrl+Shift+S"), self, activated=self.save_as_scene)

        QShortcut(QKeySequence("Ctrl+W"), self, activated=self.close)

    def add_video(self):
        url = self.url_input.text().strip()
        if not url:
            return None

        video_id = extract_video_id(url)

        if not video_id:
            self.url_input.clear()
            return None

        pixmap = fetch_thumbnail(video_id, self.placeholder_pixmap)
        node = VideoNode(pixmap, video_id)

        center = self.view.mapToScene(
            self.view.viewport().rect().center()
        )

        node.setPos(
                center.x() - node.scaled_width/2,
                center.y() - node.scaled_height/2,
        )

        self.scene.addItem(node)
        self.url_input.clear()

    def save_scene(self):
        if not self.file_path:
            return
        
        data = {
            "nodes": [
                node.to_dict()
                for node in self.scene.items()
                if isinstance(node, VideoNode)
            ],
            "view": {
                "center": {
                    "x": self.view.mapToScene(self.view.viewport().rect().center()).x(),
                    "y": self.view.mapToScene(self.view.viewport().rect().center()).y()
                },
                "zoom": self.view.transform().m11()
            }
        }

        with open(self.file_path, "w") as f:
            json.dump(data, f, indent=2)

    def save_as_scene(self):
        self.file_path, _ = QFileDialog.getSaveFileName(self, "Save Scene", "", "JSON Files (*.json)")
        self.save_scene()

    def smart_save(self):
        if self.file_path:
            self.save_scene()
        else:
            self.save_as_scene()

    def load_scene(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Load Scene", "", "JSON Files (*.json)")
        if not file_path:
            return

        self.file_path = file_path
        with open(self.file_path, "r") as f:
            data = json.load(f)

        self.scene.clear()

        for node_data in data['nodes']:
            node = VideoNode.from_dict(node_data, self.placeholder_pixmap)
            self.scene.addItem(node)

        self.view.centerOn(
                            data['view']['center']['x'],
                            data['view']['center']['y'],
        )