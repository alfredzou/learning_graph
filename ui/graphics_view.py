from PySide6.QtWidgets import QGraphicsView
from PySide6.QtCore import Qt, QPointF
from math import floor

class ZoomableGraphicsView(QGraphicsView):
    def __init__(self, scene, info_label, parent=None):
        super().__init__(scene, parent)
        self.info_label = info_label
        self.zoom_level = 1

        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.AnchorUnderMouse)
        self.setDragMode(QGraphicsView.ScrollHandDrag)

    def wheelEvent(self, event):
        zoom_factor = 1.25
        if event.angleDelta().y() > 0:
            factor = zoom_factor
        else:
            factor = 1/zoom_factor
        self.zoom_level *= factor
        self.scale(factor, factor)
        self.update_info_label(event.pos())

    def mouseMoveEvent(self, event):
        super().mouseMoveEvent(event)
        self.update_info_label(event.pos())

    def update_info_label(self, mouse_pos=None):
        center = self.mapToScene(self.viewport().rect().center())
        mouse_scene = self.mapToScene(mouse_pos) if mouse_pos else QPointF(0,0)
        text = f"Center: ({center.x():.1f}, {center.y():.1f}) | Zoom: ({self.zoom_level:.2f}) | Mouse ({mouse_scene.x():.1f}, {mouse_scene.y():.1f})"
        self.info_label.setText(text)

    def drawBackground(self, painter, rect):
        QGraphicsView.drawBackground(self, painter, rect)

        grid_size = 50
        left = floor(rect.left() / grid_size) * grid_size
        top = floor(rect.top() / grid_size) * grid_size
        
        x = left
        while x < rect.right():
            painter.setPen(Qt.lightGray)
            painter.drawLine(x, rect.top(), x, rect.bottom())
            x += grid_size

        y = top
        while y < rect.bottom():
            painter.setPen(Qt.lightGray)
            painter.drawLine(rect.left(), y, rect.right(), y)
            y += grid_size