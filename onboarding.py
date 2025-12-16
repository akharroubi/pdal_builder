"""
User Onboarding & Tutorial System for PDAL Pipeline Builder
First-run tutorial overlay with interactive tooltips and guided tour
"""
import os
import json
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QWidget, QFrame, QGraphicsDropShadowEffect, QApplication,
    QStackedWidget, QCheckBox, QScrollArea
)
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint, QRect, Signal, QSize
from PySide6.QtGui import QFont, QColor, QPainter, QPainterPath, QBrush, QPen, QPixmap

try:
    import qtawesome as qta
    HAS_QTAWESOME = True
except ImportError:
    HAS_QTAWESOME = False


# Tutorial steps configuration
TUTORIAL_STEPS = [
    {
        "title": "Welcome to PDAL Pipeline Builder! 🎉",
        "content": """Build powerful point cloud processing pipelines with a visual, node-based interface.

This quick tour will show you the key features to get started.""",
        "icon": "fa5s.hand-sparkles",
        "highlight": None,
        "position": "center"
    },
    {
        "title": "📚 Stages Library",
        "content": """The left panel contains all available PDAL stages:

• **Readers** - Load point cloud files (LAS, LAZ, E57, etc.)
• **Filters** - Process and transform data
• **Writers** - Save output files

**Drag and drop** stages onto the canvas to add them to your pipeline.""",
        "icon": "fa5s.layer-group",
        "highlight": "stages_dock",
        "position": "right"
    },
    {
        "title": "🎨 Pipeline Canvas",
        "content": """The central canvas is where you build your pipeline:

• **Drag** nodes to position them
• **Connect** nodes by dragging from output to input ports
• **Right-click** for context menu options
• **Scroll** to zoom in/out
• **Middle-click + drag** to pan

Use the floating toolbar for quick actions like undo, redo, and auto-layout.""",
        "icon": "fa5s.project-diagram",
        "highlight": "canvas",
        "position": "left"
    },
    {
        "title": "⚙️ Properties Panel",
        "content": """When you select a node, its properties appear in the right panel.

Configure parameters like:
• Input/output file paths
• Filter settings
• Processing options

Changes are reflected in real-time in the JSON preview.""",
        "icon": "fa5s.sliders-h",
        "highlight": "properties_dock",
        "position": "left"
    },
    {
        "title": "📋 Templates",
        "content": """Get started quickly with pre-built pipeline templates:

• Ground Classification
• Noise Removal
• Building Footprint Extraction
• Vegetation Analysis
• And more!

Click a template card to load it instantly.""",
        "icon": "fa5s.file-code",
        "highlight": "templates_tab",
        "position": "right"
    },
    {
        "title": "▶️ Run Your Pipeline",
        "content": """When your pipeline is ready:

1. Click **Run Pipeline** in the toolbar
2. Watch progress in the **Log Panel** below
3. View results with the **3D Preview**

You can also:
• **Export JSON** for command-line use
• **Batch Process** multiple files
• **Quick Convert** for simple format conversions""",
        "icon": "fa5s.play-circle",
        "highlight": "navbar",
        "position": "bottom"
    },
    {
        "title": "💡 Pro Tips",
        "content": """**Keyboard Shortcuts:**
• `Ctrl+N` - New project
• `Ctrl+S` - Save project
• `Ctrl+Z` / `Ctrl+Y` - Undo/Redo
• `F` - Fit all nodes in view
• `Delete` - Remove selected nodes
• `F1` - Open help documentation

**Drag & Drop Files:**
Drop LAS/LAZ files directly onto the canvas to create reader nodes automatically!""",
        "icon": "fa5s.lightbulb",
        "highlight": None,
        "position": "center"
    },
    {
        "title": "🚀 You're Ready!",
        "content": """You now know the basics of PDAL Pipeline Builder.

**Next steps:**
• Try loading a template
• Drag some stages to the canvas
• Connect nodes and run your first pipeline

Need help? Press **F1** anytime for documentation.

Happy processing! 🎯""",
        "icon": "fa5s.rocket",
        "highlight": None,
        "position": "center"
    }
]


class TutorialOverlay(QWidget):
    """Semi-transparent overlay for tutorial highlighting"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, False)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.highlight_rect = None
        self.setWindowFlags(Qt.FramelessWindowHint)
        
    def set_highlight(self, rect):
        """Set the area to highlight (leave visible)"""
        self.highlight_rect = rect
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Dark overlay
        overlay_color = QColor(0, 0, 0, 180)
        
        if self.highlight_rect:
            # Create path with hole for highlight
            path = QPainterPath()
            path.addRect(self.rect())
            
            # Add rounded rect hole
            highlight_path = QPainterPath()
            highlight_path.addRoundedRect(self.highlight_rect, 8, 8)
            path = path.subtracted(highlight_path)
            
            painter.fillPath(path, overlay_color)
            
            # Draw highlight border
            painter.setPen(QPen(QColor("#3b82f6"), 3))
            painter.drawRoundedRect(self.highlight_rect, 8, 8)
        else:
            # Full overlay
            painter.fillRect(self.rect(), overlay_color)


class TutorialCard(QFrame):
    """Tutorial step card with content and navigation"""
    
    next_clicked = Signal()
    prev_clicked = Signal()
    skip_clicked = Signal()
    finish_clicked = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_step = 0
        self.total_steps = len(TUTORIAL_STEPS)
        self.setup_ui()
        
    def setup_ui(self):
        self.setFixedSize(480, 380)
        self.setStyleSheet("""
            TutorialCard {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2d2d2d, stop:1 #1e1e1e);
                border: 2px solid #3b82f6;
                border-radius: 16px;
            }
        """)
        
        # Shadow effect
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(30)
        shadow.setColor(QColor(0, 0, 0, 150))
        shadow.setOffset(0, 10)
        self.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        # Header with icon and title
        header = QHBoxLayout()
        
        self.icon_label = QLabel()
        self.icon_label.setFixedSize(48, 48)
        self.icon_label.setStyleSheet("""
            QLabel {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #3b82f6, stop:1 #1d4ed8);
                border-radius: 24px;
            }
        """)
        self.icon_label.setAlignment(Qt.AlignCenter)
        header.addWidget(self.icon_label)
        
        self.title_label = QLabel()
        self.title_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 20px;
                font-weight: bold;
            }
        """)
        header.addWidget(self.title_label, 1)
        
        # Step indicator
        self.step_label = QLabel()
        self.step_label.setStyleSheet("color: #888; font-size: 12px;")
        header.addWidget(self.step_label)
        
        layout.addLayout(header)
        
        # Content area with scroll
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                background: transparent;
                border: none;
            }
            QScrollBar:vertical {
                background: #2d2d2d;
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #555;
                border-radius: 4px;
            }
        """)
        
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        
        self.content_label = QLabel()
        self.content_label.setWordWrap(True)
        self.content_label.setStyleSheet("""
            QLabel {
                color: #e0e0e0;
                font-size: 14px;
                line-height: 1.6;
            }
        """)
        self.content_label.setTextFormat(Qt.RichText)
        content_layout.addWidget(self.content_label)
        content_layout.addStretch()
        
        scroll.setWidget(content_widget)
        layout.addWidget(scroll, 1)
        
        # Progress dots
        self.dots_layout = QHBoxLayout()
        self.dots_layout.setAlignment(Qt.AlignCenter)
        self.dots_layout.setSpacing(8)
        
        self.dots = []
        for i in range(self.total_steps):
            dot = QLabel()
            dot.setFixedSize(10, 10)
            self.dots.append(dot)
            self.dots_layout.addWidget(dot)
        
        layout.addLayout(self.dots_layout)
        
        # Navigation buttons
        nav_layout = QHBoxLayout()
        nav_layout.setSpacing(12)
        
        self.skip_btn = QPushButton("Skip Tutorial")
        self.skip_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #888;
                border: none;
                padding: 10px 16px;
                font-size: 13px;
            }
            QPushButton:hover {
                color: #bbb;
            }
        """)
        self.skip_btn.clicked.connect(self.skip_clicked.emit)
        nav_layout.addWidget(self.skip_btn)
        
        nav_layout.addStretch()
        
        self.prev_btn = QPushButton("← Previous")
        self.prev_btn.setStyleSheet("""
            QPushButton {
                background: #3d3d3d;
                color: white;
                border: 1px solid #555;
                border-radius: 8px;
                padding: 10px 20px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #4d4d4d;
            }
            QPushButton:disabled {
                background: #2d2d2d;
                color: #555;
            }
        """)
        self.prev_btn.clicked.connect(self.prev_clicked.emit)
        nav_layout.addWidget(self.prev_btn)
        
        self.next_btn = QPushButton("Next →")
        self.next_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3b82f6, stop:1 #2563eb);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 24px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4b92ff, stop:1 #3573fb);
            }
        """)
        self.next_btn.clicked.connect(self._on_next)
        nav_layout.addWidget(self.next_btn)
        
        layout.addLayout(nav_layout)
        
        # Don't show again checkbox
        self.dont_show_checkbox = QCheckBox("Don't show this again")
        self.dont_show_checkbox.setStyleSheet("""
            QCheckBox {
                color: #888;
                font-size: 12px;
            }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
            }
        """)
        layout.addWidget(self.dont_show_checkbox, alignment=Qt.AlignCenter)
        
    def _on_next(self):
        if self.current_step >= self.total_steps - 1:
            self.finish_clicked.emit()
        else:
            self.next_clicked.emit()
    
    def set_step(self, step_index):
        """Update card content for given step"""
        self.current_step = step_index
        step = TUTORIAL_STEPS[step_index]
        
        # Update title
        self.title_label.setText(step["title"])
        
        # Update icon
        if HAS_QTAWESOME and step.get("icon"):
            icon = qta.icon(step["icon"], color='white')
            self.icon_label.setPixmap(icon.pixmap(28, 28))
        
        # Update content (convert markdown-like to HTML)
        content = step["content"]
        content = content.replace("**", "<b>").replace("**", "</b>")
        content = content.replace("\n\n", "<br><br>")
        content = content.replace("\n•", "<br>•")
        content = content.replace("•", "&#8226;")
        self.content_label.setText(content)
        
        # Update step indicator
        self.step_label.setText(f"{step_index + 1} / {self.total_steps}")
        
        # Update dots
        for i, dot in enumerate(self.dots):
            if i == step_index:
                dot.setStyleSheet("background: #3b82f6; border-radius: 5px;")
            elif i < step_index:
                dot.setStyleSheet("background: #10b981; border-radius: 5px;")
            else:
                dot.setStyleSheet("background: #3d3d3d; border-radius: 5px;")
        
        # Update buttons
        self.prev_btn.setEnabled(step_index > 0)
        
        if step_index >= self.total_steps - 1:
            self.next_btn.setText("Get Started! 🚀")
            self.skip_btn.hide()
        else:
            self.next_btn.setText("Next →")
            self.skip_btn.show()
    
    def should_not_show_again(self):
        return self.dont_show_checkbox.isChecked()


class OnboardingTutorial(QDialog):
    """Main tutorial dialog with overlay and card"""
    
    def __init__(self, main_window, parent=None):
        super().__init__(parent or main_window)
        self.main_window = main_window
        self.current_step = 0
        
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setModal(True)
        
        # Full screen overlay
        self.resize(main_window.size())
        self.move(main_window.pos())
        
        # Create overlay
        self.overlay = TutorialOverlay(self)
        self.overlay.resize(self.size())
        
        # Create tutorial card
        self.card = TutorialCard(self)
        self.card.next_clicked.connect(self.next_step)
        self.card.prev_clicked.connect(self.prev_step)
        self.card.skip_clicked.connect(self.close_tutorial)
        self.card.finish_clicked.connect(self.finish_tutorial)
        
        # Start tutorial
        self.show_step(0)
        
    def show_step(self, step_index):
        """Display a tutorial step"""
        self.current_step = step_index
        step = TUTORIAL_STEPS[step_index]
        
        # Update card
        self.card.set_step(step_index)
        
        # Handle highlighting
        highlight_name = step.get("highlight")
        highlight_rect = None
        
        if highlight_name:
            widget = self._get_widget_by_name(highlight_name)
            if widget:
                # Get widget geometry in dialog coordinates
                global_pos = widget.mapToGlobal(QPoint(0, 0))
                local_pos = self.mapFromGlobal(global_pos)
                highlight_rect = QRect(
                    local_pos.x() - 4,
                    local_pos.y() - 4,
                    widget.width() + 8,
                    widget.height() + 8
                )
        
        self.overlay.set_highlight(highlight_rect)
        
        # Position card based on step position
        self._position_card(step.get("position", "center"), highlight_rect)
        
    def _get_widget_by_name(self, name):
        """Get widget reference by name"""
        if name == "stages_dock":
            return getattr(self.main_window, 'stages_dock', None)
        elif name == "properties_dock":
            return getattr(self.main_window, 'properties_dock', None)
        elif name == "canvas":
            return getattr(self.main_window, 'graph_widget', None)
        elif name == "navbar":
            return getattr(self.main_window, 'navbar', None)
        elif name == "templates_tab":
            # Try to get templates tab
            if hasattr(self.main_window, 'library_tabs'):
                return self.main_window.library_tabs
        return None
    
    def _position_card(self, position, highlight_rect):
        """Position the tutorial card"""
        card_w, card_h = self.card.width(), self.card.height()
        dialog_w, dialog_h = self.width(), self.height()
        
        margin = 40
        
        if position == "center" or not highlight_rect:
            x = (dialog_w - card_w) // 2
            y = (dialog_h - card_h) // 2
        elif position == "right":
            x = highlight_rect.right() + margin
            y = highlight_rect.top()
            # Ensure it fits
            if x + card_w > dialog_w - margin:
                x = highlight_rect.left() - card_w - margin
            if y + card_h > dialog_h - margin:
                y = dialog_h - card_h - margin
        elif position == "left":
            x = highlight_rect.left() - card_w - margin
            y = highlight_rect.top()
            if x < margin:
                x = highlight_rect.right() + margin
            if y + card_h > dialog_h - margin:
                y = dialog_h - card_h - margin
        elif position == "bottom":
            x = (dialog_w - card_w) // 2
            y = highlight_rect.bottom() + margin
            if y + card_h > dialog_h - margin:
                y = highlight_rect.top() - card_h - margin
        else:
            x = (dialog_w - card_w) // 2
            y = (dialog_h - card_h) // 2
        
        # Clamp to screen
        x = max(margin, min(x, dialog_w - card_w - margin))
        y = max(margin, min(y, dialog_h - card_h - margin))
        
        self.card.move(x, y)
    
    def next_step(self):
        if self.current_step < len(TUTORIAL_STEPS) - 1:
            self.show_step(self.current_step + 1)
    
    def prev_step(self):
        if self.current_step > 0:
            self.show_step(self.current_step - 1)
    
    def close_tutorial(self):
        self._save_preference()
        self.accept()
    
    def finish_tutorial(self):
        self._save_preference()
        self.accept()
    
    def _save_preference(self):
        """Save 'don't show again' preference"""
        if self.card.should_not_show_again():
            config_path = os.path.join(os.path.dirname(__file__), 'user_config.json')
            config = {}
            if os.path.exists(config_path):
                try:
                    with open(config_path, 'r') as f:
                        config = json.load(f)
                except:
                    pass
            config['skip_tutorial'] = True
            try:
                with open(config_path, 'w') as f:
                    json.dump(config, f, indent=2)
            except:
                pass
    
    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.overlay.resize(self.size())
        self.show_step(self.current_step)
    
    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.close_tutorial()
        elif event.key() == Qt.Key_Right or event.key() == Qt.Key_Space:
            self.next_step()
        elif event.key() == Qt.Key_Left:
            self.prev_step()
        else:
            super().keyPressEvent(event)


class InteractiveTooltip(QFrame):
    """Enhanced tooltip with rich content for UI elements"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.ToolTip | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        self.setStyleSheet("""
            InteractiveTooltip {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2d2d2d, stop:1 #1e1e1e);
                border: 1px solid #3b82f6;
                border-radius: 8px;
            }
        """)
        
        # Shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 100))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(6)
        
        # Title
        self.title_label = QLabel()
        self.title_label.setStyleSheet("""
            QLabel {
                color: #3b82f6;
                font-size: 13px;
                font-weight: bold;
            }
        """)
        layout.addWidget(self.title_label)
        
        # Content
        self.content_label = QLabel()
        self.content_label.setWordWrap(True)
        self.content_label.setStyleSheet("""
            QLabel {
                color: #e0e0e0;
                font-size: 12px;
            }
        """)
        layout.addWidget(self.content_label)
        
        # Shortcut hint
        self.shortcut_label = QLabel()
        self.shortcut_label.setStyleSheet("""
            QLabel {
                color: #888;
                font-size: 11px;
                font-style: italic;
            }
        """)
        layout.addWidget(self.shortcut_label)
        
        self.hide_timer = QTimer()
        self.hide_timer.setSingleShot(True)
        self.hide_timer.timeout.connect(self.hide)
        
    def show_tooltip(self, title, content, shortcut="", pos=None, duration=5000):
        """Show tooltip with content"""
        self.title_label.setText(title)
        self.content_label.setText(content)
        
        if shortcut:
            self.shortcut_label.setText(f"Shortcut: {shortcut}")
            self.shortcut_label.show()
        else:
            self.shortcut_label.hide()
        
        self.adjustSize()
        
        if pos:
            # Ensure tooltip stays on screen
            screen = QApplication.primaryScreen().geometry()
            x = min(pos.x(), screen.width() - self.width() - 10)
            y = min(pos.y(), screen.height() - self.height() - 10)
            self.move(max(10, x), max(10, y))
        
        self.show()
        self.raise_()
        
        if duration > 0:
            self.hide_timer.start(duration)


# Tooltip definitions for UI elements
TOOLTIPS = {
    "btn_run": {
        "title": "▶️ Run Pipeline",
        "content": "Execute the current pipeline using PDAL.\nMake sure all nodes are properly connected.",
        "shortcut": "Ctrl+R"
    },
    "btn_stop": {
        "title": "⏹️ Stop Pipeline",
        "content": "Cancel the currently running pipeline execution.",
        "shortcut": ""
    },
    "btn_export": {
        "title": "📤 Export JSON",
        "content": "Export the pipeline as a PDAL JSON file.\nCan be used with pdal pipeline command.",
        "shortcut": ""
    },
    "btn_batch": {
        "title": "📁 Batch Process",
        "content": "Process multiple files using the current pipeline.\nGreat for large datasets.",
        "shortcut": ""
    },
    "btn_converter": {
        "title": "🔄 Quick Converter",
        "content": "Quickly convert between point cloud formats.\nNo pipeline needed!",
        "shortcut": ""
    },
    "btn_undo": {
        "title": "↩️ Undo",
        "content": "Undo the last action.",
        "shortcut": "Ctrl+Z"
    },
    "btn_redo": {
        "title": "↪️ Redo",
        "content": "Redo the last undone action.",
        "shortcut": "Ctrl+Y"
    },
    "btn_fit": {
        "title": "🔍 Fit to View",
        "content": "Zoom to fit all nodes in the viewport.",
        "shortcut": "F"
    },
    "btn_layout": {
        "title": "📐 Auto Layout",
        "content": "Automatically arrange nodes in a clean layout.",
        "shortcut": ""
    },
    "btn_clear": {
        "title": "🗑️ Clear All",
        "content": "Remove all nodes from the canvas.\nThis cannot be undone!",
        "shortcut": ""
    }
}


def should_show_tutorial():
    """Check if tutorial should be shown (first run or not skipped)"""
    config_path = os.path.join(os.path.dirname(__file__), 'user_config.json')
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
                return not config.get('skip_tutorial', False)
        except:
            pass
    return True


def show_tutorial(main_window):
    """Show the onboarding tutorial"""
    tutorial = OnboardingTutorial(main_window)
    tutorial.exec()


def setup_interactive_tooltips(main_window):
    """Setup simple native tooltips for main UI elements"""
    # Use native Qt tooltips instead of custom InteractiveTooltip to avoid clutter
    
    # Attach to navbar buttons
    if hasattr(main_window, 'navbar'):
        navbar = main_window.navbar
        
        if hasattr(navbar, 'btn_run'):
            navbar.btn_run.setToolTip("Execute current pipeline (Ctrl+R)")
        if hasattr(navbar, 'btn_stop'):
            navbar.btn_stop.setToolTip("Abort execution")
        if hasattr(navbar, 'btn_export'):
            navbar.btn_export.setToolTip("Save pipeline as JSON file")
        if hasattr(navbar, 'btn_batch'):
            navbar.btn_batch.setToolTip("Apply pipeline to multiple files")
        if hasattr(navbar, 'btn_converter'):
            navbar.btn_converter.setToolTip("Convert between formats")
    
    return None
