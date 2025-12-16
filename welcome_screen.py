"""
PDAL Pipeline Designer - Welcome Screen

Provides the application welcome screen with:
- Recent projects display and management
- Quick access to pipeline templates
- New project creation
- Project opening functionality

Author: PDAL Pipeline Designer Team
License: MIT
"""
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QPushButton, QWidget, QScrollArea, QGridLayout,
                               QFrame, QFileDialog, QMessageBox)
from PySide6.QtCore import Qt, Signal, QTimer, QSize, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QPixmap, QPainter, QColor, QFont, QIcon

try:
    import qtawesome as qta
    HAS_QTAWESOME = True
except ImportError:
    HAS_QTAWESOME = False
import os
import json
from datetime import datetime


class ProjectCard(QFrame):
    """Card widget for recent projects"""
    clicked = Signal(str)
    delete_requested = Signal(str)
    
    def __init__(self, project_path, project_info):
        super().__init__()
        self.project_path = project_path
        self.project_info = project_info
        
        self.setObjectName("ProjectCard")
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(280, 200)
        
        # Gradient card style
        self.setStyleSheet("""
            #ProjectCard {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #353535,
                    stop:1 #2b2b2b
                );
                border: 1px solid #404040;
                border-radius: 12px;
            }
            #ProjectCard:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #404040,
                    stop:1 #353535
                );
                border: 1px solid #4da6ff;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)
        
        # Preview area (placeholder for now)
        preview = QLabel()
        preview.setFixedHeight(100)
        preview.setAlignment(Qt.AlignCenter)
        preview.setStyleSheet("""
            background: qlineargradient(
                x1:0, y1:0, x2:1, y2:1,
                stop:0 #2b2b2b,
                stop:1 #353535
            );
            border-radius: 8px;
            color: #4da6ff;
            font-size: 11px;
        """)
        
        # Get node count from project info
        node_count = project_info.get('node_count', 0)
        preview.setText(f"{node_count} nodes")
        layout.addWidget(preview)
        
        # Project name
        name = os.path.basename(project_path).replace('.json', '')
        name_label = QLabel(name)
        name_label.setStyleSheet("""
            font-weight: 600;
            font-size: 13px;
            color: #e8f0ff;
            background: transparent;
        """)
        name_label.setWordWrap(True)
        layout.addWidget(name_label)
        
        # Last modified
        modified = project_info.get('modified', 'Unknown')
        date_label = QLabel(f"Modified: {modified}")
        date_label.setStyleSheet("""
            font-size: 10px;
            color: #888888;
            background: transparent;
        """)
        layout.addWidget(date_label)
        
        # Path
        path_label = QLabel(project_path)
        path_label.setStyleSheet("""
            font-size: 9px;
            color: #4a6a8c;
            background: transparent;
        """)
        path_label.setWordWrap(True)
        layout.addWidget(path_label)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.project_path)
        super().mousePressEvent(event)


class WelcomeScreen(QDialog):
    """Modern welcome screen with project management"""
    project_selected = Signal(str)  # Emits project path
    new_project_requested = Signal()
    template_selected = Signal(str)  # Emits template name
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Welcome to PDAL Pipeline Builder")
        self.setModal(True)
        self.resize(1100, 700)
        
        # Dark blue gradient background
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2b2b2b,
                    stop:0.5 #353535,
                    stop:1 #2b2b2b
                );
            }
            QPushButton {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #4da6ff,
                    stop:1 #3399ff
                );
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-weight: 600;
                font-size: 13px;
            }
            QPushButton:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #66b3ff,
                    stop:1 #4da6ff
                );
            }
            QPushButton:pressed {
                background: #3399ff;
            }
            QLabel {
                color: white;
                background: transparent;
            }
        """)
        
        self.setup_ui()
        self.load_recent_projects()
    
    def setup_ui(self):
        """Setup the welcome screen UI"""
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(50, 40, 50, 40)
        main_layout.setSpacing(30)
        
        # Header section
        header_layout = QVBoxLayout()
        header_layout.setSpacing(10)
        
        # Logo and title
        title_row = QHBoxLayout()
        logo = QLabel("◆")
        logo.setStyleSheet("font-size: 48px; color: #4da6ff;")
        title_row.addWidget(logo)
        
        title = QLabel("PDAL Pipeline Builder")
        title.setStyleSheet("font-size: 36px; font-weight: 700; color: #e8f0ff;")
        title_row.addWidget(title)
        title_row.addStretch()
        header_layout.addLayout(title_row)
        
        subtitle = QLabel("Visual Pipeline Editor for Point Cloud Processing")
        subtitle.setStyleSheet("font-size: 15px; color: #94a3b8; margin-left: 60px;")
        header_layout.addWidget(subtitle)
        
        main_layout.addLayout(header_layout)
        
        # Action buttons
        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(15)
        
        new_btn = QPushButton()
        if HAS_QTAWESOME:
            new_btn.setIcon(qta.icon('fa5s.plus', color='white'))
        new_btn.setText("New Project")
        new_btn.setFixedHeight(50)
        new_btn.clicked.connect(self.on_new_project)
        actions_layout.addWidget(new_btn)
        
        open_btn = QPushButton()
        if HAS_QTAWESOME:
            open_btn.setIcon(qta.icon('fa5s.folder-open', color='#ccc'))
        open_btn.setText("Open Project")
        open_btn.setFixedHeight(50)
        open_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #353535,
                    stop:1 #2b2b2b
                );
                border: 1px solid #404040;
            }
            QPushButton:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #404040,
                    stop:1 #353535
                );
                border: 1px solid #4da6ff;
            }
        """)
        open_btn.clicked.connect(self.on_open_project)
        actions_layout.addWidget(open_btn)
        
        actions_layout.addStretch()
        main_layout.addLayout(actions_layout)
        
        # Template projects section
        template_label = QLabel("Start from Template")
        template_label.setStyleSheet("font-size: 18px; font-weight: 600; color: #e8f0ff; margin-top: 10px;")
        main_layout.addWidget(template_label)
        
        # Template buttons
        templates_layout = QHBoxLayout()
        templates_layout.setSpacing(10)
        
        # Ground Classification (SMRF) template
        ground_btn = QPushButton("Ground Classification (SMRF)")
        if HAS_QTAWESOME:
            ground_btn.setIcon(qta.icon('fa5s.layer-group', color='#ccc'))
        ground_btn.setFixedHeight(40)
        ground_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #353535,
                    stop:1 #2b2b2b
                );
                border: 1px solid #404040;
                font-size: 12px;
            }
            QPushButton:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #404040,
                    stop:1 #353535
                );
                border: 1px solid #4da6ff;
            }
        """)
        ground_btn.clicked.connect(lambda: self.on_template_selected("Ground Classification (SMRF)"))
        templates_layout.addWidget(ground_btn)
        
        # DTM Generation template
        dtm_btn = QPushButton("DTM Generation")
        if HAS_QTAWESOME:
            dtm_btn.setIcon(qta.icon('fa5s.mountain', color='#ccc'))
        dtm_btn.setFixedHeight(40)
        dtm_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #353535,
                    stop:1 #2b2b2b
                );
                border: 1px solid #404040;
                font-size: 12px;
            }
            QPushButton:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #404040,
                    stop:1 #353535
                );
                border: 1px solid #4da6ff;
            }
        """)
        dtm_btn.clicked.connect(lambda: self.on_template_selected("DTM Generation"))
        templates_layout.addWidget(dtm_btn)
        
        # DSM Generation template
        dsm_btn = QPushButton("DSM Generation")
        if HAS_QTAWESOME:
            dsm_btn.setIcon(qta.icon('fa5s.chart-area', color='#ccc'))
        dsm_btn.setFixedHeight(40)
        dsm_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #353535,
                    stop:1 #2b2b2b
                );
                border: 1px solid #404040;
                font-size: 12px;
            }
            QPushButton:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #404040,
                    stop:1 #353535
                );
                border: 1px solid #4da6ff;
            }
        """)
        dsm_btn.clicked.connect(lambda: self.on_template_selected("DSM Generation"))
        templates_layout.addWidget(dsm_btn)
        
        # HAG template
        hag_btn = QPushButton("Height Above Ground")
        if HAS_QTAWESOME:
            hag_btn.setIcon(qta.icon('fa5s.ruler-vertical', color='#ccc'))
        hag_btn.setFixedHeight(40)
        hag_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #353535,
                    stop:1 #2b2b2b
                );
                border: 1px solid #404040;
                font-size: 12px;
            }
            QPushButton:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #404040,
                    stop:1 #353535
                );
                border: 1px solid #4da6ff;
            }
        """)
        hag_btn.clicked.connect(lambda: self.on_template_selected("Height Above Ground (HAG)"))
        templates_layout.addWidget(hag_btn)
        
        templates_layout.addStretch()
        main_layout.addLayout(templates_layout)
        
        # Recent projects section
        recent_label = QLabel("Recent Projects")
        recent_label.setStyleSheet("font-size: 18px; font-weight: 600; color: #e8f0ff; margin-top: 10px;")
        main_layout.addWidget(recent_label)
        
        # Projects grid
        self.projects_scroll = QScrollArea()
        self.projects_scroll.setWidgetResizable(True)
        self.projects_scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }
            QScrollBar:vertical {
                background: rgba(255, 255, 255, 0.05);
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: rgba(77, 166, 255, 0.5);
                border-radius: 5px;
            }
            QScrollBar::handle:vertical:hover {
                background: rgba(59, 130, 246, 0.7);
            }
        """)
        
        projects_container = QWidget()
        self.projects_grid = QGridLayout()
        self.projects_grid.setSpacing(20)
        self.projects_grid.setContentsMargins(0, 0, 0, 0)
        projects_container.setLayout(self.projects_grid)
        
        self.projects_scroll.setWidget(projects_container)
        main_layout.addWidget(self.projects_scroll, 1)
        
        # Footer
        footer = QLabel("Press Ctrl+N to create a new project • Ctrl+O to open")
        footer.setStyleSheet("font-size: 11px; color: #475569; margin-top: 10px;")
        footer.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(footer)
        
        self.setLayout(main_layout)
    
    def load_recent_projects(self):
        """Load and display recent projects"""
        # Clear existing cards
        while self.projects_grid.count():
            item = self.projects_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Get recent projects from settings
        recent_projects = self.get_recent_projects()
        
        if not recent_projects:
            # Show empty state
            empty_label = QLabel("No recent projects\nCreate a new project to get started!")
            empty_label.setAlignment(Qt.AlignCenter)
            empty_label.setStyleSheet("""
                font-size: 14px;
                color: #64748b;
                padding: 60px;
            """)
            self.projects_grid.addWidget(empty_label, 0, 0)
            return
        
        # Add project cards in grid (3 columns)
        row, col = 0, 0
        for project_path, project_info in recent_projects.items():
            if os.path.exists(project_path):
                card = ProjectCard(project_path, project_info)
                card.clicked.connect(self.on_project_selected)
                self.projects_grid.addWidget(card, row, col)
                
                col += 1
                if col >= 3:
                    col = 0
                    row += 1
    
    def get_recent_projects(self):
        """Get recent projects from config file"""
        config_path = os.path.join(os.path.expanduser("~"), ".pdal_pipeline_builder", "recent_projects.json")
        
        if not os.path.exists(config_path):
            return {}
        
        try:
            with open(config_path, 'r') as f:
                data = json.load(f)
                # Sort by modified time
                sorted_projects = dict(sorted(
                    data.items(),
                    key=lambda x: x[1].get('timestamp', 0),
                    reverse=True
                )[:9])  # Show max 9 recent projects
                return sorted_projects
        except:
            return {}
    
    def save_recent_project(self, project_path, node_count=0):
        """Save project to recent list"""
        config_dir = os.path.join(os.path.expanduser("~"), ".pdal_pipeline_builder")
        os.makedirs(config_dir, exist_ok=True)
        config_path = os.path.join(config_dir, "recent_projects.json")
        
        # Load existing
        recent = {}
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r') as f:
                    recent = json.load(f)
            except:
                pass
        
        # Add/update project
        recent[project_path] = {
            'modified': datetime.now().strftime('%Y-%m-%d %H:%M'),
            'timestamp': datetime.now().timestamp(),
            'node_count': node_count
        }
        
        # Keep only last 20 projects
        if len(recent) > 20:
            sorted_items = sorted(recent.items(), key=lambda x: x[1].get('timestamp', 0), reverse=True)
            recent = dict(sorted_items[:20])
        
        # Save
        try:
            with open(config_path, 'w') as f:
                json.dump(recent, f, indent=2)
        except:
            pass
    
    def on_new_project(self):
        """Handle new project button"""
        self.new_project_requested.emit()
        self.accept()
    
    def on_open_project(self):
        """Handle open project button"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Open Project",
            "",
            "PDAL Project Files (*.json)"
        )
        
        if file_path:
            self.project_selected.emit(file_path)
            self.accept()
    
    def on_project_selected(self, project_path):
        """Handle project card click"""
        if os.path.exists(project_path):
            self.project_selected.emit(project_path)
            self.accept()
        else:
            QMessageBox.warning(
                self,
                "Project Not Found",
                f"The project file no longer exists:\n{project_path}"
            )
            self.load_recent_projects()
    
    def on_template_selected(self, template_name):
        """Handle template button click"""
        self.template_selected.emit(template_name)
        self.accept()
