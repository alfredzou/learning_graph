from PySide6.QtWidgets import QGraphicsItem
from PySide6.QtCore import QRectF, Qt
from services.youtube import extract_video_id, fetch_thumbnail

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
