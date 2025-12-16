"""
Enhanced Node Graph Customizations for ParaView-style Interface
Adds grid, minimap, better connection styling, and interactive features
"""
from PySide6.QtWidgets import (QGraphicsView, QGraphicsScene, QWidget, QVBoxLayout, 
                                QHBoxLayout, QLabel, QPushButton, QFrame, QGraphicsRectItem,
                                QGraphicsLineItem, QGraphicsTextItem)
from PySide6.QtCore import Qt, QRectF, QPointF, Signal, QTimer
from PySide6.QtGui import QPen, QColor, QBrush, QPainter, QFont, QPainterPath
import math

class GridOverlay(QGraphicsRectItem):
    """
    Grid overlay for the node graph canvas (ParaView-style)
    """
    def __init__(self, rect, grid_size=50):
        super().__init__(rect)
        self.grid_size = grid_size
        self.setPen(QPen(Qt.NoPen))
        self.setZValue(-1000)  # Behind everything
        
    def paint(self, painter, option, widget):
        painter.setRenderHint(QPainter.Antialiasing, False)
        
        # Draw background
        painter.fillRect(self.rect(), QColor(25, 30, 35))
        
        # Draw grid
        rect = self.rect()
        left = int(rect.left()) - (int(rect.left()) % self.grid_size)
        top = int(rect.top()) - (int(rect.top()) % self.grid_size)
        
        # Major grid lines (every 5 cells)
        major_pen = QPen(QColor(45, 50, 55), 1)
        minor_pen = QPen(QColor(35, 40, 45), 1)
        
        # Vertical lines
        x = left
        while x < rect.right():
            if x % (self.grid_size * 5) == 0:
                painter.setPen(major_pen)
            else:
                painter.setPen(minor_pen)
            painter.drawLine(int(x), int(rect.top()), int(x), int(rect.bottom()))
            x += self.grid_size
        
        # Horizontal lines
        y = top
        while y < rect.bottom():
            if y % (self.grid_size * 5) == 0:
                painter.setPen(major_pen)
            else:
                painter.setPen(minor_pen)
            painter.drawLine(int(rect.left()), int(y), int(rect.right()), int(y))
            y += self.grid_size


class MiniMapWidget(QFrame):
    """
    Minimap widget showing overview of the node graph
    """
    clicked = Signal(QPointF)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(200, 150)
        self.setStyleSheet("""
            QFrame {
                background-color: rgba(20, 25, 30, 200);
                border: 2px solid #3d3d3d;
                border-radius: 6px;
            }
        """)
        
        self.scene = None
        self.view_rect = QRectF()
        self.nodes_rects = []
        
    def set_scene(self, scene):
        """Set the scene to monitor"""
        self.scene = scene
        
    def update_view_rect(self, rect):
        """Update the visible viewport rectangle"""
        self.view_rect = rect
        self.update()
        
    def update_nodes(self, nodes):
        """Update node positions"""
        self.nodes_rects = []
        for node in nodes:
            try:
                pos = node.pos()
                # Check if pos is a tuple/list or QPointF
                if isinstance(pos, (list, tuple)):
                    x, y = pos[0], pos[1]
                else:
                    x, y = pos.x(), pos.y()
                self.nodes_rects.append(QRectF(x, y, 100, 60))
            except (AttributeError, IndexError, TypeError):
                # Skip nodes with invalid positions
                continue
        self.update()
        
    def paintEvent(self, event):
        super().paintEvent(event)
        
        if not self.scene:
            return
            
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Get scene bounds
        scene_rect = self.scene.sceneRect()
        if scene_rect.isEmpty():
            scene_rect = QRectF(-1000, -1000, 2000, 2000)
        
        # Calculate scale
        widget_rect = self.rect().adjusted(10, 10, -10, -10)
        scale_x = widget_rect.width() / scene_rect.width()
        scale_y = widget_rect.height() / scene_rect.height()
        scale = min(scale_x, scale_y)
        
        # Draw nodes
        painter.setPen(QPen(QColor(100, 150, 255), 1))
        painter.setBrush(QBrush(QColor(60, 100, 180, 150)))
        
        for node_rect in self.nodes_rects:
            mapped = QRectF(
                (node_rect.x() - scene_rect.x()) * scale + 10,
                (node_rect.y() - scene_rect.y()) * scale + 10,
                node_rect.width() * scale,
                node_rect.height() * scale
            )
            painter.drawRect(mapped)
        
        # Draw viewport
        if not self.view_rect.isEmpty():
            painter.setPen(QPen(QColor(255, 200, 0), 2))
            painter.setBrush(Qt.NoBrush)
            
            mapped_view = QRectF(
                (self.view_rect.x() - scene_rect.x()) * scale + 10,
                (self.view_rect.y() - scene_rect.y()) * scale + 10,
                self.view_rect.width() * scale,
                self.view_rect.height() * scale
            )
            painter.drawRect(mapped_view)
    
    def mousePressEvent(self, event):
        """Handle click to navigate"""
        if not self.scene:
            return
            
        scene_rect = self.scene.sceneRect()
        if scene_rect.isEmpty():
            scene_rect = QRectF(-1000, -1000, 2000, 2000)
        
        widget_rect = self.rect().adjusted(10, 10, -10, -10)
        scale_x = widget_rect.width() / scene_rect.width()
        scale_y = widget_rect.height() / scene_rect.height()
        scale = min(scale_x, scale_y)
        
        # Map click to scene coordinates
        click_x = (event.pos().x() - 10) / scale + scene_rect.x()
        click_y = (event.pos().y() - 10) / scale + scene_rect.y()
        
        self.clicked.emit(QPointF(click_x, click_y))


class ConnectionFlowAnimation:
    """
    Animated flow effect for connections (like ParaView)
    """
    def __init__(self, graph):
        self.graph = graph
        self.timer = QTimer()
        self.timer.setInterval(50)
        self.timer.timeout.connect(self.animate_step)
        self.offset = 0
        self.is_running = False
        
    def start(self):
        """Start animation"""
        self.is_running = True
        self.timer.start()
        
    def stop(self):
        """Stop animation"""
        self.is_running = False
        self.timer.stop()
        
    def animate_step(self):
        """Animate one step"""
        self.offset = (self.offset + 1) % 20
        # Force redraw of connections
        if hasattr(self.graph, 'viewer'):
            viewer = self.graph.viewer()
            if viewer:
                viewer.viewport().update()


class NodeGraphEnhancer:
    """
    Main class to enhance the node graph with ParaView-style features
    """
    def __init__(self, graph, graph_widget):
        self.graph = graph
        self.graph_widget = graph_widget
        self.minimap = None
        self.grid_overlay = None
        self.flow_animation = None
        
    def apply_enhancements(self):
        """Apply all enhancements"""
        self._setup_grid()
        self._setup_minimap()
        self._setup_connection_styling()
        self._setup_flow_animation()
        
    def _setup_grid(self):
        """Add grid overlay to the scene"""
        viewer = self.graph.viewer()
        if viewer and viewer.scene():
            scene = viewer.scene()
            scene_rect = scene.sceneRect()
            
            # Expand scene rect for grid
            expanded_rect = scene_rect.adjusted(-5000, -5000, 5000, 5000)
            
            self.grid_overlay = GridOverlay(expanded_rect, grid_size=50)
            scene.addItem(self.grid_overlay)
            
            # Update scene rect
            scene.setSceneRect(expanded_rect)
    
    def _setup_minimap(self):
        """Add minimap widget"""
        viewer = self.graph.viewer()
        if not viewer:
            return
            
        self.minimap = MiniMapWidget(viewer)
        self.minimap.set_scene(viewer.scene())
        
        # Position minimap in bottom-right corner
        self.minimap.move(viewer.width() - 220, viewer.height() - 170)
        self.minimap.show()
        
        # Connect signals
        self.minimap.clicked.connect(self._on_minimap_clicked)
        
        # Update minimap periodically
        self.minimap_timer = QTimer()
        self.minimap_timer.setInterval(200)
        self.minimap_timer.timeout.connect(self._update_minimap)
        self.minimap_timer.start()
        
        # Handle resize
        viewer.resizeEvent = self._create_resize_handler(viewer.resizeEvent)
    
    def _create_resize_handler(self, original_resize):
        """Create resize event handler that updates minimap position"""
        def new_resize(event):
            original_resize(event)
            if self.minimap:
                viewer = self.graph.viewer()
                self.minimap.move(viewer.width() - 220, viewer.height() - 170)
        return new_resize
    
    def _update_minimap(self):
        """Update minimap with current view"""
        if not self.minimap:
            return
            
        viewer = self.graph.viewer()
        if viewer:
            # Update view rect
            view_rect = viewer.mapToScene(viewer.viewport().rect()).boundingRect()
            self.minimap.update_view_rect(view_rect)
            
            # Update nodes
            nodes = self.graph.all_nodes()
            self.minimap.update_nodes(nodes)
    
    def _on_minimap_clicked(self, scene_pos):
        """Handle minimap click"""
        viewer = self.graph.viewer()
        if viewer:
            viewer.centerOn(scene_pos)
    
    def _setup_connection_styling(self):
        """Enhance connection styling"""
        # This would require modifying NodeGraphQt internals
        # For now, we'll set some viewer properties
        viewer = self.graph.viewer()
        if viewer:
            viewer.setRenderHint(QPainter.Antialiasing, True)
            viewer.setRenderHint(QPainter.SmoothPixmapTransform, True)
            viewer.setRenderHint(QPainter.TextAntialiasing, True)
    
    def _setup_flow_animation(self):
        """Setup flow animation for connections"""
        self.flow_animation = ConnectionFlowAnimation(self.graph)
    
    def start_flow_animation(self):
        """Start connection flow animation"""
        if self.flow_animation:
            self.flow_animation.start()
    
    def stop_flow_animation(self):
        """Stop connection flow animation"""
        if self.flow_animation:
            self.flow_animation.stop()


def apply_paraview_style(graph, graph_widget):
    """
    Apply ParaView-style enhancements to a node graph
    
    Args:
        graph: NodeGraph instance
        graph_widget: The graph widget
        
    Returns:
        NodeGraphEnhancer instance
    """
    enhancer = NodeGraphEnhancer(graph, graph_widget)
    enhancer.apply_enhancements()
    return enhancer
