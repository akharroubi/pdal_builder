"""
'Did You Know?' Tips System
Shows periodic helpful tips to users about features they might not know about
"""

import json
import random
from datetime import datetime, timedelta
from pathlib import Path
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QCheckBox, QFrame
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont

try:
    import qtawesome as qta
    HAS_QTAWESOME = True
except ImportError:
    HAS_QTAWESOME = False


# Collection of helpful tips
TIPS = [
    {
        "title": "Pipeline Structure: R → F → W",
        "content": "Every PDAL pipeline follows a simple pattern:\n\n"
                   "📥 **Readers** (R) - Load your point cloud data\n"
                   "⚙️ **Filters** (F) - Process and transform the data\n"
                   "💾 **Writers** (W) - Save the results\n\n"
                   "Connect them in order: Reader → Filter(s) → Writer",
        "icon": "fa5s.project-diagram"
    },
    {
        "title": "Three Pipeline Views",
        "content": "Switch between three synchronized views:\n\n"
                   "🎨 **Pipeline Canvas** - Visual node editor\n"
                   "📝 **Pipeline JSON** - Editable JSON with syntax highlighting\n"
                   "📊 **Pipeline Table** - Overview of all stages\n\n"
                   "Changes in one view update all others automatically!",
        "icon": "fa5s.th-large"
    },
    {
        "title": "Keyboard Shortcuts",
        "content": "Speed up your workflow:\n\n"
                   "⌨️ **Delete** - Remove selected nodes\n"
                   "⌨️ **F** - Fit all nodes in view\n"
                   "⌨️ **Ctrl+Z** - Undo\n"
                   "⌨️ **Ctrl+Y** - Redo\n"
                   "⌨️ **Ctrl+S** - Save project",
        "icon": "fa5s.keyboard"
    },
    {
        "title": "Batch Processing",
        "content": "Process multiple files at once!\n\n"
                   "1. Create your pipeline with a Reader\n"
                   "2. Click **Batch Process** button\n"
                   "3. Select input folder and output folder\n"
                   "4. Watch as all files are processed automatically\n\n"
                   "Perfect for processing entire datasets!",
        "icon": "fa5s.layer-group"
    },
    {
        "title": "3D Preview",
        "content": "Visualize your point clouds in 3D!\n\n"
                   "• Click **View** button on Reader nodes\n"
                   "• Rotate, zoom, and pan the view\n"
                   "• Color by different attributes (Z, Intensity, Classification)\n"
                   "• Toggle Eye-Dome Lighting for better depth perception\n\n"
                   "Great for quality checking your data!",
        "icon": "fa5s.cube"
    },
    {
        "title": "Template Library",
        "content": "Don't start from scratch!\n\n"
                   "Use pre-built templates for common tasks:\n"
                   "• Ground Classification\n"
                   "• Noise Removal\n"
                   "• Building Extraction\n"
                   "• Vegetation Analysis\n\n"
                   "Templates are sorted by usage - most used at the top!",
        "icon": "fa5s.file-code"
    },
    {
        "title": "Advanced Parameters",
        "content": "Fine-tune your processing:\n\n"
                   "Each node has **Basic** and **Advanced** parameters.\n\n"
                   "• Basic parameters are shown by default\n"
                   "• Click **Show Advanced Parameters** for expert options\n\n"
                   "Start simple, go advanced when needed!",
        "icon": "fa5s.sliders-h"
    },
    {
        "title": "Quick Converter",
        "content": "Convert files without building a pipeline!\n\n"
                   "Click **Quick Converter** button to:\n"
                   "• Convert LAS ↔ LAZ ↔ E57 ↔ PLY\n"
                   "• Compress point clouds\n"
                   "• Change coordinate systems\n\n"
                   "Perfect for simple format conversions!",
        "icon": "fa5s.exchange-alt"
    },
    {
        "title": "Drag & Drop Files",
        "content": "Speed up your workflow:\n\n"
                   "Drag point cloud files directly onto the canvas!\n\n"
                   "• LAS/LAZ files → Creates LAS Reader\n"
                   "• E57 files → Creates E57 Reader\n"
                   "• PLY files → Creates PLY Reader\n\n"
                   "File path is automatically set!",
        "icon": "fa5s.file-import"
    },
    {
        "title": "Pipeline Validation",
        "content": "Catch errors before running:\n\n"
                   "The JSON view shows real-time validation:\n"
                   "✅ **Valid JSON** - Green indicator\n"
                   "❌ **Invalid** - Red indicator with error message\n\n"
                   "Fix issues before clicking Run!",
        "icon": "fa5s.check-circle"
    },
    {
        "title": "Auto-Save",
        "content": "Never lose your work!\n\n"
                   "Projects are automatically saved every 5 minutes to:\n"
                   "`autosave.json`\n\n"
                   "If the app crashes, your work is safe!\n\n"
                   "You can also manually save with Ctrl+S",
        "icon": "fa5s.save"
    },
    {
        "title": "Export to JSON",
        "content": "Use your pipelines anywhere!\n\n"
                   "Click **Export JSON** to save your pipeline as a .json file.\n\n"
                   "Then run it from command line:\n"
                   "`pdal pipeline my_pipeline.json`\n\n"
                   "Perfect for automation and scripting!",
        "icon": "fa5s.file-export"
    },
    {
        "title": "Node Metadata",
        "content": "Inspect your data:\n\n"
                   "Click **Info** button on Reader nodes to see:\n"
                   "• Point count\n"
                   "• Spatial extent\n"
                   "• Available dimensions\n"
                   "• Coordinate system\n\n"
                   "Know your data before processing!",
        "icon": "fa5s.info-circle"
    },
    {
        "title": "Canvas Navigation",
        "content": "Master the canvas:\n\n"
                   "🖱️ **Left-click + drag** - Select multiple nodes\n"
                   "🖱️ **Middle-click + drag** - Pan the view\n"
                   "🖱️ **Scroll wheel** - Zoom in/out\n"
                   "🖱️ **Right-click** - Context menu\n\n"
                   "Use the **Fit View** button to see all nodes!",
        "icon": "fa5s.mouse-pointer"
    },
    {
        "title": "Connect Nodes",
        "content": "Build your pipeline flow:\n\n"
                   "Click and drag from an **output port** (right side)\n"
                   "to an **input port** (left side).\n\n"
                   "Data flows from left to right:\n"
                   "Reader → Filter → Filter → Writer\n\n"
                   "Disconnect by right-clicking the connection!",
        "icon": "fa5s.link"
    }
]


class TipsManager:
    """Manages the tips system and tracks when to show tips."""
    
    def __init__(self):
        self.config_file = Path.home() / '.pdal_pipeline_builder' / 'tips_config.json'
        self.config_file.parent.mkdir(exist_ok=True)
        self.config = self.load_config()
    
    def load_config(self):
        """Load tips configuration."""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        
        return {
            'enabled': True,
            'last_shown': None,
            'shown_count': 0,
            'shown_tips': [],
            'interval_minutes': 30  # Show tip every 30 minutes
        }
    
    def save_config(self):
        """Save tips configuration."""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
        except:
            pass
    
    def should_show_tip(self):
        """Check if it's time to show a tip."""
        if not self.config['enabled']:
            return False
        
        # Always show first tip
        if self.config['shown_count'] == 0:
            return True
        
        # Check time since last tip
        if self.config['last_shown']:
            last_shown = datetime.fromisoformat(self.config['last_shown'])
            interval = timedelta(minutes=self.config['interval_minutes'])
            
            if datetime.now() - last_shown < interval:
                return False
        
        return True
    
    def get_next_tip(self):
        """Get the next tip to show."""
        # Get tips that haven't been shown yet
        unshown_tips = [
            tip for i, tip in enumerate(TIPS)
            if i not in self.config['shown_tips']
        ]
        
        # If all tips shown, reset and shuffle
        if not unshown_tips:
            self.config['shown_tips'] = []
            unshown_tips = TIPS.copy()
        
        # Pick a random unshown tip
        tip = random.choice(unshown_tips)
        tip_index = TIPS.index(tip)
        
        # Mark as shown
        self.config['shown_tips'].append(tip_index)
        self.config['shown_count'] += 1
        self.config['last_shown'] = datetime.now().isoformat()
        self.save_config()
        
        return tip
    
    def set_enabled(self, enabled):
        """Enable or disable tips."""
        self.config['enabled'] = enabled
        self.save_config()
    
    def reset(self):
        """Reset tips to show all again."""
        self.config['shown_tips'] = []
        self.config['shown_count'] = 0
        self.save_config()


class TipDialog(QDialog):
    """Dialog to show a helpful tip."""
    
    def __init__(self, tip, parent=None):
        super().__init__(parent)
        self.setWindowTitle("💡 Did You Know?")
        self.setModal(False)
        self.resize(500, 350)
        
        # Modern styling
        self.setStyleSheet("""
            QDialog {
                background-color: #1e1e1e;
            }
            QLabel {
                color: #e0e0e0;
            }
            QPushButton {
                background-color: #2563eb;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #1d4ed8;
            }
            QPushButton#close_btn {
                background-color: #444;
            }
            QPushButton#close_btn:hover {
                background-color: #555;
            }
            QCheckBox {
                color: #aaa;
                font-size: 11px;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Icon and title
        header_layout = QHBoxLayout()
        
        if HAS_QTAWESOME and 'icon' in tip:
            icon_label = QLabel()
            icon_pixmap = qta.icon(tip['icon'], color='#3b82f6').pixmap(48, 48)
            icon_label.setPixmap(icon_pixmap)
            header_layout.addWidget(icon_label)
        
        title = QLabel(tip['title'])
        title.setFont(QFont('Segoe UI', 16, QFont.Bold))
        title.setStyleSheet("color: #3b82f6;")
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        
        # Separator
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("background-color: #333;")
        layout.addWidget(line)
        
        # Content
        content = QLabel(tip['content'])
        content.setWordWrap(True)
        content.setFont(QFont('Segoe UI', 11))
        content.setStyleSheet("color: #d4d4d4; line-height: 1.6;")
        layout.addWidget(content)
        
        layout.addStretch()
        
        # Bottom section
        bottom_layout = QVBoxLayout()
        
        # Checkbox to disable tips
        self.dont_show_checkbox = QCheckBox("Don't show tips anymore")
        bottom_layout.addWidget(self.dont_show_checkbox)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        close_btn = QPushButton("Got it!")
        close_btn.setObjectName("close_btn")
        close_btn.clicked.connect(self.accept)
        button_layout.addWidget(close_btn)
        
        next_btn = QPushButton("Next Tip →")
        next_btn.clicked.connect(self.show_next_tip)
        button_layout.addWidget(next_btn)
        
        bottom_layout.addLayout(button_layout)
        layout.addLayout(bottom_layout)
        
        self.setLayout(layout)
    
    def show_next_tip(self):
        """Show the next tip."""
        manager = TipsManager()
        next_tip = manager.get_next_tip()
        
        # Create new dialog
        new_dialog = TipDialog(next_tip, self.parent())
        self.close()
        new_dialog.exec()
    
    def accept(self):
        """Handle dialog close."""
        if self.dont_show_checkbox.isChecked():
            manager = TipsManager()
            manager.set_enabled(False)
        super().accept()


def show_tip_if_needed(parent=None):
    """Show a tip if it's time to do so."""
    manager = TipsManager()
    
    if manager.should_show_tip():
        tip = manager.get_next_tip()
        dialog = TipDialog(tip, parent)
        dialog.show()  # Non-blocking
        return True
    
    return False


def show_random_tip(parent=None):
    """Show a random tip (for manual trigger)."""
    tip = random.choice(TIPS)
    dialog = TipDialog(tip, parent)
    dialog.exec()
