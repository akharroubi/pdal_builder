"""
PDAL Pipeline Designer - Main Application

A visual node-based pipeline editor for PDAL (Point Data Abstraction Library).
This module contains the main application window and entry point.

Author: PDAL Pipeline Designer Team
License: MIT
"""

import sys
import os
import subprocess
import platform
import json
import tempfile
import glob
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QDockWidget, QTabWidget, 
    QWidget, QVBoxLayout, QHBoxLayout, QToolBar, QMessageBox, QFileDialog,
    QScrollArea, QLabel, QPushButton, QFrame, QSpacerItem, QSizePolicy, QButtonGroup,
    QTextEdit, QProgressBar, QDialog, QMenu, QLineEdit, QGraphicsView
)
from PySide6.QtGui import QAction, QIcon, QKeySequence, QShortcut, QCloseEvent, QColor, QCursor, QPalette
from PySide6.QtCore import Qt, QThread, Signal, QSize, QTimer, QFileInfo, QObject, QEvent

try:
    import qtawesome as qta
    HAS_QTAWESOME = True
except ImportError:
    HAS_QTAWESOME = False
    print("Warning: qtawesome not installed. Install with: pip install qtawesome")

from NodeGraphQt import NodeGraph, BaseNode

from config import STAGE_DEFS, TEMPLATES
from pdal_nodes import register_pdal_nodes
from pipeline_logic import PipelineGenerator
from widgets import LogWidget, PropertiesPanel, TemplateCard, StageCard, MetadataDialog, Preview3DWindow
from enhanced_widgets import EditableJsonEditor, PipelineTableViewer, EnhancedPropertiesPanel
from converter_dialog import QuickConverterDialog
from paraview_theme import apply_paraview_theme
try:
    from node_graph_enhancements import apply_paraview_style
    from enhanced_viewers import UniversalDataViewer
    HAS_ENHANCEMENTS = True
except ImportError:
    HAS_ENHANCEMENTS = False
    print("Warning: Enhanced features not available. Install missing dependencies.")

try:
    from onboarding import should_show_tutorial, show_tutorial, setup_interactive_tooltips
    HAS_ONBOARDING = True
except ImportError:
    HAS_ONBOARDING = False

try:
    from tips_system import TipsManager, show_tip_if_needed, show_random_tip
    HAS_TIPS = True
except ImportError:
    HAS_TIPS = False

try:
    from template_manager import TemplateUsageTracker
    HAS_TEMPLATE_TRACKING = True
except ImportError:
    HAS_TEMPLATE_TRACKING = False

# Production Features
try:
    from config_manager import ConfigManager
    from pipeline_validator import PipelineValidationEngine, quick_validate
    from enhanced_logging import EnhancedLogger
    from help_system import HelpDialog, get_stage_tooltip
    from config_ui import PreferencesDialog, ValidationResultsDialog
    from validation import PipelineValidator
    from smart_suggestions import SmartSuggestionEngine
    from suggestions_ui import SuggestionsPanel, PipelineRecommendationsWidget
    from theme_manager import ThemeManager
    HAS_PRODUCTION_FEATURES = True
except ImportError as e:
    HAS_PRODUCTION_FEATURES = False
    print(f"Warning: Production features not available: {e}")

def setup_geo_environment():
    if 'GDAL_DATA' in os.environ and 'PROJ_LIB' in os.environ: return
    base_path = sys.prefix
    library_path = os.path.join(base_path, 'Library')
    share_path = os.path.join(library_path, 'share')
    gdal_path = os.path.join(share_path, 'gdal')
    proj_path = os.path.join(share_path, 'proj')
    if os.path.exists(gdal_path): os.environ['GDAL_DATA'] = gdal_path
    if os.path.exists(proj_path): os.environ['PROJ_LIB'] = proj_path
    bin_path = os.path.join(library_path, 'bin')
    if os.path.exists(bin_path) and bin_path not in os.environ['PATH']:
        os.environ['PATH'] = bin_path + os.pathsep + os.environ['PATH']

def apply_global_style(app):
    """Applies a cohesive modern dark theme to the application."""
    app.setStyle('Fusion')
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(30, 30, 30))
    palette.setColor(QPalette.WindowText, QColor(220, 220, 220))
    palette.setColor(QPalette.Base, QColor(25, 25, 25))
    palette.setColor(QPalette.AlternateBase, QColor(35, 35, 35))
    palette.setColor(QPalette.ToolTipBase, QColor(255, 255, 255))
    palette.setColor(QPalette.ToolTipText, QColor(255, 255, 255))
    palette.setColor(QPalette.Text, QColor(220, 220, 220))
    palette.setColor(QPalette.Button, QColor(45, 45, 45))
    palette.setColor(QPalette.ButtonText, QColor(220, 220, 220))
    palette.setColor(QPalette.BrightText, QColor(255, 0, 0))
    palette.setColor(QPalette.Link, QColor(42, 130, 218))
    palette.setColor(QPalette.Highlight, QColor(42, 130, 218))
    palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
    app.setPalette(palette)

    # Stylesheet for specific controls
    app.setStyleSheet("""
        QMainWindow, QDialog, QWidget {
            background: qlineargradient(
                x1:0, y1:0, x2:1, y2:1,
                stop:0 #0a1628,
                stop:0.5 #132840,
                stop:1 #0a1628
            );
            color: #e8f0ff;
            font-family: 'Segoe UI', Arial, sans-serif;
            font-size: 11px;
        }
        
        QMenuBar {
            background: qlineargradient(
                x1:0, y1:0, x2:0, y2:1,
                stop:0 #1e3a5f,
                stop:1 #0f1f3a
            );
            color: #e8f0ff;
            border-bottom: 1px solid #2d5a8c;
            padding: 4px;
        }
        QMenuBar::item {
            padding: 6px 12px;
            border-radius: 4px;
        }
        QMenuBar::item:selected { 
            background: rgba(59, 130, 246, 0.3);
        }
        
        QMenu {
            background: qlineargradient(
                x1:0, y1:0, x2:0, y2:1,
                stop:0 #1e3a5f,
                stop:1 #0f1f3a
            );
            color: #e8f0ff;
            border: 1px solid #2d5a8c;
            border-radius: 6px;
            padding: 4px;
        }
        QMenu::item {
            padding: 8px 30px 8px 20px;
            border-radius: 4px;
        }
        QMenu::item:selected { 
            background: rgba(59, 130, 246, 0.4);
        }
        
        QDockWidget {
            titlebar-close-icon: url(close.png);
            titlebar-normal-icon: url(float.png);
        }
        QDockWidget::title {
            background: qlineargradient(
                x1:0, y1:0, x2:0, y2:1,
                stop:0 #1e3a5f,
                stop:1 #0f1f3a
            );
            padding: 8px;
            border-bottom: 1px solid #2d5a8c;
            color: #e8f0ff;
            font-weight: 600;
        }
        
        QTabWidget::pane {
            border: 1px solid #2d5a8c;
            background: rgba(10, 22, 40, 0.6);
            border-radius: 4px;
        }
        QTabBar::tab {
            background: qlineargradient(
                x1:0, y1:0, x2:0, y2:1,
                stop:0 #1a2f4a,
                stop:1 #0f1f3a
            );
            color: #94a3b8;
            padding: 8px 20px;
            border-top-left-radius: 6px;
            border-top-right-radius: 6px;
            margin-right: 2px;
            border: 1px solid #2d5a8c;
            border-bottom: none;
        }
        QTabBar::tab:selected {
            background: qlineargradient(
                x1:0, y1:0, x2:0, y2:1,
                stop:0 #2563eb,
                stop:1 #1e40af
            );
            color: white;
            border-top: 2px solid #3b82f6;
        }
        QTabBar::tab:hover {
            background: qlineargradient(
                x1:0, y1:0, x2:0, y2:1,
                stop:0 #2a4a7a,
                stop:1 #1a2f4a
            );
        }
        
        QScrollBar:vertical {
            border: none;
            background: rgba(255, 255, 255, 0.05);
            width: 10px;
            margin: 0;
            border-radius: 5px;
        }
        QScrollBar::handle:vertical {
            background: rgba(59, 130, 246, 0.5);
            min-height: 20px;
            border-radius: 5px;
        }
        QScrollBar::handle:vertical:hover { 
            background: rgba(59, 130, 246, 0.7);
        }
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
        
        QScrollBar:horizontal {
            border: none;
            background: rgba(255, 255, 255, 0.05);
            height: 10px;
            margin: 0;
            border-radius: 5px;
        }
        QScrollBar::handle:horizontal {
            background: rgba(59, 130, 246, 0.5);
            min-width: 20px;
            border-radius: 5px;
        }
        QScrollBar::handle:horizontal:hover { 
            background: rgba(59, 130, 246, 0.7);
        }
        
        QMessageBox { 
            background: qlineargradient(
                x1:0, y1:0, x2:1, y2:1,
                stop:0 #1e3a5f,
                stop:1 #0f1f3a
            );
            color: white;
        }
        
        QPushButton {
            background: qlineargradient(
                x1:0, y1:0, x2:0, y2:1,
                stop:0 #2563eb,
                stop:1 #1e40af
            );
            color: white;
            border: none;
            border-radius: 6px;
            padding: 8px 16px;
            font-weight: 600;
        }
        QPushButton:hover {
            background: qlineargradient(
                x1:0, y1:0, x2:0, y2:1,
                stop:0 #3b82f6,
                stop:1 #2563eb
            );
        }
        QPushButton:pressed {
            background: #1e40af;
        }
        QPushButton:disabled {
            background: #1a2f4a;
            color: #64748b;
        }
    """)
    
class PdalWorker(QThread):
    finished = Signal(str, bool)
    progress = Signal(str, str)  # message, color
    stage_update = Signal(str, str)  # stage_name, status
    
    def __init__(self, command_args, parent=None, pipeline_json=None):
        super().__init__(parent)
        self.command_args = command_args
        self.pipeline_json = pipeline_json
        self.start_time = None
        self.process = None
        
    def run(self):
        import time
        import json
        self.start_time = time.time()
        env = os.environ.copy()
        
        # Parse pipeline to get stage info
        stages = []
        if self.pipeline_json:
            try:
                pipeline = json.loads(self.pipeline_json)
                if 'pipeline' in pipeline:
                    stages = pipeline['pipeline']
                elif isinstance(pipeline, list):
                    stages = pipeline
            except: pass
        
        total_stages = len(stages)
        self.progress.emit(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━", "#666")
        self.progress.emit(f"[START] PIPELINE EXECUTION STARTED", "#3b82f6")
        self.progress.emit(f"   Total stages: {total_stages}", "#888")
        self.progress.emit(f"   Started at: {time.strftime('%H:%M:%S')}", "#888")
        self.progress.emit(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━", "#666")
        
        # Log each stage
        for i, stage in enumerate(stages):
            stage_type = stage.get('type', 'unknown')
            stage_tag = stage.get('tag', f'stage_{i}')
            self.progress.emit(f"   [{i+1}/{total_stages}] {stage_type}", "#aaa")
            self.stage_update.emit(stage_tag, 'pending')
        
        self.progress.emit("", "#666")
        self.progress.emit(f"[RUNNING] Executing PDAL pipeline...", "#ffc107")
        
        try:
            startupinfo = None
            if platform.system() == 'Windows':
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            
            # Use Popen with merged stderr into stdout for simpler streaming
            self.process = subprocess.Popen(
                self.command_args,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,  # Merge stderr into stdout
                text=True,
                encoding='utf-8',
                errors='replace',
                env=env,
                startupinfo=startupinfo,
                bufsize=1  # Line buffered
            )
            
            output_lines = []
            
            # Stream output line by line
            if self.process.stdout:
                for line in self.process.stdout:
                    line = line.strip()
                    if line:
                        output_lines.append(line)
                        self.progress.emit(f"   {line}", "#aaa")
            
            self.process.wait()
            
            elapsed = time.time() - self.start_time
            
            self.progress.emit("", "#666")
            self.progress.emit(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━", "#666")
            
            if self.process.returncode == 0:
                self.progress.emit(f"[+] PIPELINE COMPLETED SUCCESSFULLY", "#4caf50")
                self.progress.emit(f"   Duration: {elapsed:.2f} seconds", "#888")
                self.progress.emit(f"   Finished at: {time.strftime('%H:%M:%S')}", "#888")
                self.progress.emit(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━", "#666")
                self.finished.emit("Pipeline completed successfully.", True)
            else:
                self.progress.emit(f"[X] PIPELINE FAILED", "#f44336")
                self.progress.emit(f"   Duration: {elapsed:.2f} seconds", "#888")
                self.progress.emit(f"   Exit code: {self.process.returncode}", "#f44336")
                self.progress.emit(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━", "#666")
                error_msg = '\n'.join(output_lines[-10:]) if output_lines else "Pipeline execution failed."
                self.finished.emit(error_msg, False)
                
        except FileNotFoundError:
            self.progress.emit(f"[X] ERROR: PDAL executable not found", "#f44336")
            self.progress.emit(f"   Please ensure PDAL is installed and in PATH", "#ff9800")
            self.progress.emit(f"   Try: conda install -c conda-forge pdal", "#ff9800")
            self.finished.emit("PDAL executable not found. Please install PDAL.", False)
        except Exception as e:
            self.progress.emit(f"[X] ERROR: {str(e)}", "#f44336")
            self.finished.emit(str(e), False)
        finally:
            self.process = None
    
    def kill(self):
        """Forcefully terminates the running subprocess."""
        if self.process:
            try:
                self.process.kill()
            except Exception:
                pass

# --- ABOUT DIALOG ---
class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("About")
        self.resize(400, 300)
        self.setStyleSheet("""
            QDialog { background-color: #2b2b2b; color: white; }
            QLabel { color: #ccc; font-size: 13px; }
            QLabel#Title { font-size: 20px; font-weight: bold; color: #3b82f6; margin-bottom: 10px; }
            QPushButton { background: #444; color: white; border: none; padding: 8px 20px; border-radius: 4px; font-weight: bold;}
            QPushButton:hover { background: #555; }
        """)
        
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        self.setLayout(layout)
        
        # Logo/Title
        title = QLabel("PDAL Pipeline Builder")
        title.setObjectName("Title")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Info
        info_text = """
        <p align="center" style="font-size: 14px; color: #aaa;"><b>Version 1.0.0</b></p>
        <p align="center" style="color: #888;"> 2025 Geospatial Tools Inc.</p>
        <br>
        <p align="center">A powerful visual editor for constructing<br>
        PDAL point cloud processing pipelines.</p>
        <br>
        <p align="center"><b>Developer:</b><br>Abderrazzaq Kharroubi</p>
        """
        info = QLabel(info_text)
        info.setTextFormat(Qt.RichText)
        info.setAlignment(Qt.AlignCenter)
        layout.addWidget(info)
        
        layout.addSpacing(20)
        
        # Close Button
        btn_close = QPushButton("Close")
        btn_close.clicked.connect(self.accept)
        layout.addWidget(btn_close, 0, Qt.AlignCenter)

# --- BATCH PROCESSING ---
class BatchWorker(QThread):
    progress = Signal(int, str)
    finished = Signal()

    def __init__(self, json_template, input_files, output_dir):
        super().__init__()
        self.json_template = json_template
        self.input_files = input_files
        self.output_dir = output_dir
        self.is_running = True

    def run(self):
        env = os.environ.copy()
        total = len(self.input_files)
        
        for i, fpath in enumerate(self.input_files):
            if not self.is_running: break
            
            filename = os.path.basename(fpath)
            name, ext = os.path.splitext(filename)
            output_path = os.path.join(self.output_dir, f"{name}_processed{ext}")
            
            # Normalize paths for PDAL JSON
            safe_input = fpath.replace('\\', '/')
            safe_output = output_path.replace('\\', '/')
            
            # Replace placeholders in the template
            current_json = self.json_template.replace("INPUT_FILE", safe_input)
            if "OUTPUT_FILE" in current_json:
                current_json = current_json.replace("OUTPUT_FILE", safe_output)
            
            # Create temp file for execution
            with tempfile.NamedTemporaryFile(delete=False, suffix='.json', mode='w', encoding='utf-8') as tmp:
                tmp.write(current_json)
                tmp_name = tmp.name
                
            self.progress.emit(int((i / total) * 100), f"Processing {filename}...")
            
            try:
                startupinfo = None
                if platform.system() == 'Windows':
                    startupinfo = subprocess.STARTUPINFO()
                    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                
                result = subprocess.run(
                    ['pdal', 'pipeline', tmp_name], 
                    capture_output=True, text=True, encoding='utf-8', errors='replace',
                    env=env, startupinfo=startupinfo
                )
                
                if result.returncode != 0:
                    self.progress.emit(int((i / total) * 100), f"Error {filename}: {result.stderr}")
            except Exception as e:
                 self.progress.emit(int((i / total) * 100), f"Exception {filename}: {e}")
            finally:
                if os.path.exists(tmp_name):
                    try: os.unlink(tmp_name)
                    except: pass
        
        self.progress.emit(100, "Batch Processing Complete.")
        self.finished.emit()

    def stop(self):
        self.is_running = False

class BatchProcessDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Batch Processing Queue")
        self.resize(600, 400)
        self.setStyleSheet("""
            QDialog { background-color: #2b2b2b; color: white; }
            QLabel { color: #ccc; font-weight: bold; }
            QLineEdit { background: #1e1e1e; border: 1px solid #444; color: white; padding: 6px; border-radius: 4px; }
            QPushButton { background: #444; color: white; border: none; padding: 6px 12px; border-radius: 4px; }
            QPushButton:hover { background: #555; }
            QTextEdit { background: #1e1e1e; border: 1px solid #333; color: #aaa; font-family: Consolas; }
            QProgressBar { border: 1px solid #444; border-radius: 4px; text-align: center; color: white; }
            QProgressBar::chunk { background-color: #3b82f6; width: 10px; margin: 0.5px; }
        """)
        
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)
        
        # Input
        self.layout.addWidget(QLabel("Input Directory (Look for .las, .laz, .e57):"))
        h1 = QHBoxLayout()
        self.in_edit = QLineEdit()
        btn_in = QPushButton()
        if HAS_QTAWESOME:
            btn_in.setIcon(qta.icon('fa5s.folder-open', color='#b0b0b0'))
        btn_in.setText("Browse")
        btn_in.clicked.connect(self.browse_in)
        h1.addWidget(self.in_edit)
        h1.addWidget(btn_in)
        self.layout.addLayout(h1)
        
        # Output
        self.layout.addWidget(QLabel("Output Directory:"))
        h2 = QHBoxLayout()
        self.out_edit = QLineEdit()
        btn_out = QPushButton()
        if HAS_QTAWESOME:
            btn_out.setIcon(qta.icon('fa5s.folder-open', color='#b0b0b0'))
        btn_out.setText("Browse")
        btn_out.clicked.connect(self.browse_out)
        h2.addWidget(self.out_edit)
        h2.addWidget(btn_out)
        self.layout.addLayout(h2)
        
        self.layout.addSpacing(10)
        
        # Logs & Progress
        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)
        self.layout.addWidget(self.log_area)
        
        self.pbar = QProgressBar()
        self.layout.addWidget(self.pbar)
        
        # Actions
        h3 = QHBoxLayout()
        self.btn_run = QPushButton()
        if HAS_QTAWESOME:
            self.btn_run.setIcon(qta.icon('fa5s.play', color='white'))
        self.btn_run.setText("Start Batch")
        self.btn_run.setStyleSheet("background-color: #2563eb; font-weight: bold;")
        # Parent will disconnect/reconnect this
        self.btn_close = QPushButton()
        if HAS_QTAWESOME:
            self.btn_close.setIcon(qta.icon('fa5s.times', color='#b0b0b0'))
        self.btn_close.setText("Close")
        self.btn_close.clicked.connect(self.reject)
        h3.addWidget(self.btn_run)
        h3.addWidget(self.btn_close)
        self.layout.addLayout(h3)
    
    def browse_in(self):
        d = QFileDialog.getExistingDirectory(self, "Select Input Folder")
        if d: self.in_edit.setText(d)
        
    def browse_out(self):
        d = QFileDialog.getExistingDirectory(self, "Select Output Folder")
        if d: self.out_edit.setText(d)

# --- LIVE JSON PREVIEW ---
class JsonPreviewWidget(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        self.text_edit = QTextEdit()
        self.text_edit.setReadOnly(True)
        self.text_edit.setStyleSheet("""
            QTextEdit { 
                background-color: #1e1e1e; 
                color: #a3d49f; 
                font-family: 'Consolas', monospace; 
                font-size: 11px; 
                border: none; 
                padding: 10px;
            }
        """)
        layout.addWidget(self.text_edit)
        self.setLayout(layout)

    def update_json(self, json_str):
        self.text_edit.setText(json_str)

# --- CANVAS TOOLBAR ---
class CanvasToolbar(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(40)
        self.setStyleSheet("""
            QFrame {
                background-color: #2b2b2b;
                border: 1px solid #3d3d3d;
                border-radius: 6px;
            }
            QPushButton {
                background-color: transparent;
                border: none;
                border-radius: 4px;
                color: #ccc;
                padding: 8px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #3d3d3d; color: white; }
            QPushButton#Danger:hover { background-color: #451a1a; color: #ef4444; }
            QFrame#HLine { background-color: #3d3d3d; max-height: 1px; margin: 4px 4px; }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(6)
        self.setLayout(layout)
        
        # 1. Undo / Redo
        self.btn_undo = QPushButton()
        if HAS_QTAWESOME:
            self.btn_undo.setIcon(qta.icon('fa5s.undo', color='#b0b0b0'))
        else:
            self.btn_undo.setText("")
        self.btn_undo.setToolTip("Ctrl+Z")
        layout.addWidget(self.btn_undo)

        self.btn_redo = QPushButton()
        if HAS_QTAWESOME:
            self.btn_redo.setIcon(qta.icon('fa5s.redo', color='#b0b0b0'))
        else:
            self.btn_redo.setText("")
        self.btn_redo.setToolTip("Ctrl+Shift+Z")
        layout.addWidget(self.btn_redo)

        self.add_line(layout)
        
        # 2. Fit View
        self.btn_fit = QPushButton()
        if HAS_QTAWESOME:
            self.btn_fit.setIcon(qta.icon('fa5s.expand', color='#b0b0b0'))
        else:
            self.btn_fit.setText("")
        self.btn_fit.setToolTip("Fit all nodes (F)")
        layout.addWidget(self.btn_fit)
        
        self.add_line(layout)
        
        # 3. Auto Layout
        self.btn_layout = QPushButton()
        if HAS_QTAWESOME:
            self.btn_layout.setIcon(qta.icon('fa5s.sitemap', color='#b0b0b0'))
        else:
            self.btn_layout.setText("")
        self.btn_layout.setToolTip("Organize nodes automatically")
        layout.addWidget(self.btn_layout)
        
        # 4. Clear
        self.btn_clear = QPushButton()
        if HAS_QTAWESOME:
            self.btn_clear.setIcon(qta.icon('fa5s.trash', color='#ef4444'))
        else:
            self.btn_clear.setText("")
        self.btn_clear.setObjectName("Danger")
        self.btn_clear.setToolTip("Delete all nodes")
        layout.addWidget(self.btn_clear)
        
        layout.addStretch()

    def add_line(self, layout):
        line = QFrame()
        line.setObjectName("HLine")
        line.setFrameShape(QFrame.HLine)
        layout.addWidget(line)

class ModernNavBar(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(45)  # Reduced height
        self.setStyleSheet("""
            QFrame { 
                background-color: #181818; 
                border-bottom: 1px solid #000000; 
            }
            QLabel#AppTitle { 
                color: #888; 
                font-family: 'Segoe UI', sans-serif;
                font-size: 11px; 
                font-weight: 600; 
                padding-left: 12px;
                padding-right: 15px;
                background-color: transparent;
                letter-spacing: 0.5px;
            }
            
            QPushButton { 
                background-color: transparent; 
                border: none; 
                color: #b0b0b0; 
                font-family: 'Segoe UI', sans-serif;
                font-size: 13px; 
                padding: 0 15px; 
                height: 100%;
                font-weight: 600;
            }
            QPushButton:hover { 
                background-color: #252525; 
                color: #ffffff; 
                border-bottom: 2px solid #3b82f6;
            }
            QPushButton:pressed { background-color: #111; }

            /* Primary Action Button */
            QPushButton#PrimaryBtn { 
                background-color: #2563eb; 
                color: white; 
                font-weight: 600;
                margin: 10px 15px;
                border-radius: 4px;
                padding: 0 20px;
                height: auto;
                border: none;
            }
            QPushButton#PrimaryBtn:hover { 
                background-color: #1d4ed8; 
                margin-top: 9px; /* subtle shift */
            }
            
            /* Secondary Button */
            QPushButton#SecondaryBtn {
                border: 1px solid #444;
                color: #ddd;
                margin: 10px 5px;
                border-radius: 4px;
                padding: 0 15px;
                height: auto;
            }
            QPushButton#SecondaryBtn:hover {
                background-color: #333;
                border-color: #666;
            }
            
            /* Stop Button */
            QPushButton#StopBtn {
                background-color: #dc2626;
                color: white;
                font-weight: 600;
                margin: 10px 5px;
                border-radius: 4px;
                padding: 0 15px;
                height: auto;
                border: none;
            }
            QPushButton#StopBtn:hover {
                background-color: #b91c1c;
            }

            QFrame#Separator { 
                background-color: #333; 
                width: 1px; 
                height: 24px; 
                margin: 0 5px; 
            }
        """)
        
        self.layout = QHBoxLayout()
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)
        self.setLayout(self.layout)
        
        # Add minimal app title
        app_title = QLabel("PDAL PIPELINE BUILDER")
        app_title.setObjectName("AppTitle")
        self.layout.addWidget(app_title)
        
        # Add spacer to push action buttons to the right
        self.layout.addStretch()
        
        # Execution Actions (keep only these - others are in menu bar)
        self.btn_converter = QPushButton()
        if HAS_QTAWESOME:
            self.btn_converter.setIcon(qta.icon('fa5s.exchange-alt', color='#ddd'))
        self.btn_converter.setText("Quick Converter")
        self.btn_converter.setObjectName("SecondaryBtn")
        self.btn_converter.setToolTip("Convert between LAS, LAZ, E57, PLY, CSV formats")
        
        self.btn_batch = QPushButton()
        if HAS_QTAWESOME:
            self.btn_batch.setIcon(qta.icon('fa5s.layer-group', color='#ddd'))
        self.btn_batch.setText("Batch Process")
        self.btn_batch.setObjectName("SecondaryBtn")
        self.btn_batch.setToolTip("Apply pipeline to multiple files at once")
        
        self.btn_export = QPushButton()
        if HAS_QTAWESOME:
            self.btn_export.setIcon(qta.icon('fa5s.file-export', color='#ddd'))
        self.btn_export.setText("Export JSON")
        self.btn_export.setObjectName("SecondaryBtn")
        
        self.btn_run = QPushButton()
        if HAS_QTAWESOME:
            self.btn_run.setIcon(qta.icon('fa5s.play', color='white'))
        self.btn_run.setText("Run Pipeline")
        self.btn_run.setObjectName("PrimaryBtn")
        self.btn_run.setCursor(Qt.PointingHandCursor)
        
        self.btn_stop = QPushButton()
        if HAS_QTAWESOME:
            self.btn_stop.setIcon(qta.icon('fa5s.stop', color='white'))
        self.btn_stop.setText("Stop")
        self.btn_stop.setObjectName("StopBtn")
        self.btn_stop.setToolTip("Abort execution")
        self.btn_stop.setVisible(False)
        self.btn_stop.setCursor(Qt.PointingHandCursor)
        
        self.layout.addWidget(self.btn_converter)
        self.layout.addWidget(self.btn_batch)
        self.layout.addWidget(self.btn_export)
        self.layout.addWidget(self.btn_run)
        self.layout.addWidget(self.btn_stop)

    def add_separator(self):
        sep = QFrame()
        sep.setObjectName("Separator")
        sep.setFixedSize(1, 24)
        self.layout.addWidget(sep)

# --- FEATURE: GRAPH INTERACTION FILTER (Drag & Drop + Tab Search) ---
class GraphInteractionFilter(QObject):
    def __init__(self, graph):
        super().__init__()
        self.graph = graph

    def eventFilter(self, obj, event):
        # --- TAB SEARCH (Quick Add) ---
        if event.type() == QEvent.KeyPress and event.key() == Qt.Key_Tab:
            self.show_quick_add_menu()
            return True
        
        # --- OS FILE DRAG & DROP ---
        elif event.type() == QEvent.DragEnter:
            if event.mimeData().hasUrls():
                event.acceptProposedAction()
                return True
        elif event.type() == QEvent.DragMove:
            if event.mimeData().hasUrls():
                event.acceptProposedAction()
                return True
        elif event.type() == QEvent.Drop:
            if event.mimeData().hasUrls():
                self.graph.data_dropped.emit(event.mimeData(), event.pos())
                event.acceptProposedAction()
                return True
        
        return super().eventFilter(obj, event)

    def show_quick_add_menu(self):
        # Create a custom QMenu for quick adding nodes
        from config import STAGE_DEFS
        
        menu = QMenu()
        menu.setStyleSheet("""
            QMenu { 
                background-color: #252525; 
                color: #fff; 
                border: 1px solid #444; 
                padding: 5px;
            } 
            QMenu::item {
                padding: 5px 20px 5px 20px;
            }
            QMenu::item:selected { 
                background-color: #3b82f6; 
                border-radius: 3px;
            }
        """)
        
        # Group by category
        categories = {}
        for node_type, defs in STAGE_DEFS.items():
            cat = defs['category']
            if cat not in categories: categories[cat] = []
            
            # Construct the exact class identifier used by NodeGraphQt registration
            # Logic must match register_pdal_nodes in pdal_nodes.py
            # Format: Category.CamelCaseNode
            unique_class_name = node_type.replace('.', '_').title().replace('_', '') + 'Node'
            full_identifier = f"{cat}.{unique_class_name}"
            
            categories[cat].append((defs['label'], full_identifier))
            
        for cat in sorted(categories.keys()):
            cat_menu = menu.addMenu(cat)
            for label, full_identifier in categories[cat]:
                # Use a factory function/default argument to bind the specific identifier
                action = cat_menu.addAction(label)
                action.triggered.connect(lambda checked=False, ident=full_identifier: self.create_node_at_cursor(ident))
        
        menu.exec(QCursor.pos())

    def create_node_at_cursor(self, node_identifier):
        # Get mouse position in scene coords
        viewer = self.graph.viewer()
        # Map global cursor pos to viewer pos, then to scene pos
        cursor_pos = viewer.mapFromGlobal(QCursor.pos())
        
        # Check if cursor is within the viewer's viewport
        if viewer.viewport().rect().contains(cursor_pos):
            # Cursor is over the canvas - use cursor position
            scene_pos = viewer.mapToScene(cursor_pos)
        else:
            # Cursor is outside canvas - use center of visible area
            center = viewer.viewport().rect().center()
            scene_pos = viewer.mapToScene(center)
        
        try:
            self.graph.create_node(node_identifier, pos=[scene_pos.x(), scene_pos.y()])
        except Exception as e:
            print(f"Error creating node {node_identifier}: {e}")

class PdalApp(QMainWindow):
    def __init__(self, project_path=None):
        super().__init__()
        self.setWindowTitle("PDAL Pipeline Builder")
        self.resize(1600, 900)
        self.other_windows = []
        self.worker = None
        self.batch_worker = None
        self.is_dirty = False
        self.current_project_path = project_path 
        
        # --- PRODUCTION FEATURES INITIALIZATION ---
        if HAS_PRODUCTION_FEATURES:
            self.config = ConfigManager()
            self.logger = EnhancedLogger()
            self.validator = PipelineValidationEngine()
            self.suggestion_engine = SmartSuggestionEngine()
            self.theme_manager = ThemeManager()
            
            self.logger.info("="*60)
            self.logger.info("PDAL Pipeline Builder - Application Started")
            self.logger.info("="*60)
            
            # Restore window geometry
            geometry = self.config.restore_window_geometry("MainWindow")
            if geometry:
                self.restoreGeometry(geometry)
        else:
            self.config = None
            self.logger = None
            self.validator = None
            self.suggestion_engine = None
            self.theme_manager = None

        # --- FLOW ANIMATION ---
        self.flow_timer = QTimer(self)
        self.flow_timer.setInterval(200) 
        self.flow_timer.timeout.connect(self.animate_flow_step)
        self.flow_state = False

        # --- AUTO SAVE TIMER ---
        self.autosave_timer = QTimer(self)
        if HAS_PRODUCTION_FEATURES and self.config:
            interval = self.config.get_auto_save_interval() * 1000  # Convert to ms
            self.autosave_timer.setInterval(interval)
        else:
            self.autosave_timer.setInterval(300000) # 5 minutes default
        self.autosave_timer.timeout.connect(self.auto_save)
        if not HAS_PRODUCTION_FEATURES or (self.config and self.config.get_auto_save_enabled()):
            self.autosave_timer.start()
        
        # --- TEMPLATE USAGE TRACKING ---
        if HAS_TEMPLATE_TRACKING:
            self.template_tracker = TemplateUsageTracker()
        else:
            self.template_tracker = None
        
        # --- TIPS SYSTEM ---
        if HAS_TIPS:
            self.tips_timer = QTimer(self)
            self.tips_timer.setInterval(30 * 60 * 1000)  # 30 minutes
            self.tips_timer.timeout.connect(lambda: show_tip_if_needed(self))
            self.tips_timer.start()
        else:
            self.tips_timer = None

        self.tabs = QTabWidget()
        
        # Main Navbar
        nav_toolbar = QToolBar()
        nav_toolbar.setObjectName("MainNavToolBar")
        nav_toolbar.setMovable(False)
        nav_toolbar.setFloatable(False)
        self.navbar = ModernNavBar()
        nav_toolbar.addWidget(self.navbar)
        nav_toolbar.setStyleSheet("QToolBar { border: none; background: #181818; spacing: 0px; padding: 0px; }")
        self.addToolBar(Qt.TopToolBarArea, nav_toolbar)
        
        self.setCentralWidget(self.tabs)
        self.graph = NodeGraph()
        
        # --- GRAPH SETUP ---
        self.graph_widget = self.graph.widget
        # Enable drops on the widget level
        self.graph_widget.setAcceptDrops(True)
        
        # Enable node selection on canvas
        viewer = self.graph.viewer()
        viewer.setRubberBandSelectionMode(Qt.IntersectsItemShape)
        viewer.setDragMode(QGraphicsView.RubberBandDrag)
        
        # --- FEATURE: INSTALL INTERACTION FILTER (Drag & Drop + Tab) ---
        self.interaction_filter = GraphInteractionFilter(self.graph)
        self.graph.viewer().installEventFilter(self.interaction_filter)
        
        self.tabs.addTab(self.graph_widget, "Pipeline Canvas")
        
        # Add enhanced JSON editor with bidirectional sync
        self.json_editor = EditableJsonEditor()
        self.json_editor.json_changed.connect(self.apply_json_to_graph)
        self.tabs.addTab(self.json_editor, "Pipeline JSON")
        
        # Add table viewer as third tab
        self.table_viewer = PipelineTableViewer()
        self.table_viewer.stage_selected.connect(self.on_table_stage_selected)
        self.tabs.addTab(self.table_viewer, "Pipeline Table")
        
        # Connect tab changes to update views
        self.tabs.currentChanged.connect(self.on_tab_changed)
        
        # --- FLOATING TOOLBAR SETUP ---
        self.canvas_toolbar = CanvasToolbar(self.graph_widget)
        self.canvas_toolbar.move(20, 20)
        self.canvas_toolbar.show()
        
        register_pdal_nodes(self.graph)
        
        # Apply ParaView-style enhancements
        # Apply ParaView-style enhancements
        if HAS_ENHANCEMENTS:
            self.graph_enhancer = apply_paraview_style(self.graph, self.graph_widget)
        else:
            self.graph_enhancer = None
        
        self.setup_docks()
        self.create_menu_bar()
        self.connect_actions()
        self.setup_shortcuts()
        
        # Signals
        self.graph.node_selection_changed.connect(self.on_node_selection_changed)
        self.graph.node_created.connect(self.on_node_created_wrapper)
        self.graph.nodes_deleted.connect(self.mark_dirty)
        self.graph.port_connected.connect(self.mark_dirty)
        self.graph.port_disconnected.connect(self.mark_dirty)
        self.graph.data_dropped.connect(self.on_node_dropped)
        self.props_panel.property_changed.connect(self.mark_dirty)
        
        self.props_panel.inspect_requested.connect(self.show_metadata)
        self.props_panel.preview_requested.connect(self.show_preview)
        
        # Live Preview
        self.graph.nodes_deleted.connect(self.update_live_preview)
        self.graph.port_disconnected.connect(self.update_live_preview)
        self.props_panel.property_changed.connect(self.update_live_preview)
        self.graph.node_created.connect(self.update_live_preview)

        self.log_registered_nodes()
        
        # Setup interactive tooltips for new users
        if HAS_ONBOARDING:
            self.interactive_tooltip = setup_interactive_tooltips(self)
        
        # Show first-run tutorial after window is displayed
        if HAS_ONBOARDING and should_show_tutorial():
            QTimer.singleShot(500, self.show_onboarding_tutorial)
        
        # Load project if provided
        if self.current_project_path:
            QTimer.singleShot(100, lambda: self.load_project_file(self.current_project_path))

    def setup_docks(self):
        """Setup all dock widgets."""
        # Stages Library with search
        stages_container = QWidget()
        stages_container_layout = QVBoxLayout()
        stages_container_layout.setContentsMargins(8, 8, 8, 8)
        stages_container_layout.setSpacing(8)
        
        # Search field
        self.stage_search = QLineEdit()
        self.stage_search.setPlaceholderText("Search stages...")
        self.stage_search.setStyleSheet("""
            QLineEdit {
                background: #252525;
                color: white;
                border: 1px solid #3d3d3d;
                border-radius: 4px;
                padding: 6px;
            }
            QLineEdit:focus {
                border: 1px solid #3b82f6;
            }
        """)
        self.stage_search.textChanged.connect(self.filter_stages)
        stages_container_layout.addWidget(self.stage_search)
        
        # Stages scroll area
        stages_scroll = QScrollArea()
        stages_scroll.setWidgetResizable(True)
        stages_widget = QWidget()
        self.stages_layout = QVBoxLayout()
        self.stages_layout.setSpacing(4)
        self.stages_layout.setContentsMargins(0, 0, 0, 0)
        stages_widget.setLayout(self.stages_layout)
        stages_scroll.setWidget(stages_widget)
        stages_container_layout.addWidget(stages_scroll)
        
        stages_container.setLayout(stages_container_layout)
        self.populate_stages()
        
        # Templates Library
        templates_scroll = QScrollArea()
        templates_scroll.setWidgetResizable(True)
        templates_widget = QWidget()
        self.template_layout = QVBoxLayout()
        self.template_layout.setSpacing(8)
        self.template_layout.setContentsMargins(8, 8, 8, 8)
        templates_widget.setLayout(self.template_layout)
        templates_scroll.setWidget(templates_widget)
        self.populate_templates()
        
        # Library Tabs
        library_layout = QVBoxLayout()
        library_layout.setContentsMargins(0, 0, 0, 0)
        library_widget = QWidget()
        self.library_tabs = QTabWidget()
        self.library_tabs.addTab(stages_container, "Stages")
        self.library_tabs.addTab(templates_scroll, "Templates")
        library_layout.addWidget(self.library_tabs)
        library_widget.setLayout(library_layout)
        palette_dock = QDockWidget("Library", self)
        palette_dock.setObjectName("LibraryDock")
        palette_dock.setWidget(library_widget)
        self.addDockWidget(Qt.LeftDockWidgetArea, palette_dock)

        self.props_panel = EnhancedPropertiesPanel()
        props_dock = QDockWidget("Properties", self)
        props_dock.setObjectName("PropertiesDock")
        props_dock.setWidget(self.props_panel)
        self.addDockWidget(Qt.RightDockWidgetArea, props_dock)

        self.log_panel = LogWidget()
        log_dock = QDockWidget("System Logs", self)
        log_dock.setObjectName("SystemLogsDock")
        log_dock.setWidget(self.log_panel)
        self.addDockWidget(Qt.BottomDockWidgetArea, log_dock)
        
        # Suggestions are now shown inline when selecting nodes

    def create_menu_bar(self):
        """Create menu bar with all production features."""
        menubar = self.menuBar()
        
        # File Menu
        file_menu = menubar.addMenu("File")
        
        new_action = QAction("New Project", self)
        new_action.setShortcut("Ctrl+N")
        if HAS_QTAWESOME:
            new_action.setIcon(qta.icon('fa5s.file', color='#3b82f6'))
        new_action.triggered.connect(self.open_new_window)
        file_menu.addAction(new_action)
        
        open_action = QAction("Open Project...", self)
        open_action.setShortcut("Ctrl+O")
        if HAS_QTAWESOME:
            open_action.setIcon(qta.icon('fa5s.folder-open', color='#3b82f6'))
        open_action.triggered.connect(self.load_project)
        file_menu.addAction(open_action)
        
        save_action = QAction("Save Project", self)
        save_action.setShortcut("Ctrl+S")
        if HAS_QTAWESOME:
            save_action.setIcon(qta.icon('fa5s.save', color='#3b82f6'))
        save_action.triggered.connect(self.save_project)
        file_menu.addAction(save_action)
        
        file_menu.addSeparator()
        
        # Recent Files submenu
        if HAS_PRODUCTION_FEATURES and self.config:
            self.recent_menu = file_menu.addMenu("Recent Projects")
            if HAS_QTAWESOME:
                self.recent_menu.setIcon(qta.icon('fa5s.history', color='#3b82f6'))
            self.update_recent_files_menu()
        
        file_menu.addSeparator()
        
        quit_action = QAction("Exit", self)
        quit_action.setShortcut("Ctrl+Q")
        if HAS_QTAWESOME:
            quit_action.setIcon(qta.icon('fa5s.times', color='#f44336'))
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)
        
        # Edit Menu
        edit_menu = menubar.addMenu("Edit")
        
        # Template Manager
        template_action = QAction("Manage Templates...", self)
        if HAS_QTAWESOME:
            template_action.setIcon(qta.icon('fa5s.layer-group', color='#3b82f6'))
        template_action.triggered.connect(self.show_template_manager)
        edit_menu.addAction(template_action)
        
        edit_menu.addSeparator()
        
        if HAS_PRODUCTION_FEATURES:
            prefs_action = QAction("Preferences...", self)
            prefs_action.setShortcut("Ctrl+,")
            if HAS_QTAWESOME:
                prefs_action.setIcon(qta.icon('fa5s.cog', color='#3b82f6'))
            prefs_action.triggered.connect(self.show_preferences_dialog)
            edit_menu.addAction(prefs_action)
            
            edit_menu.addSeparator()
        
        # View Menu
        view_menu = menubar.addMenu("View")
        
        # Fit to View action
        fit_action = QAction("Fit to View", self)
        fit_action.setShortcut("F")
        if HAS_QTAWESOME:
            fit_action.setIcon(qta.icon('fa5s.expand', color='#3b82f6'))
        fit_action.triggered.connect(self.fit_view)
        view_menu.addAction(fit_action)
        
        # Auto Layout action
        layout_action = QAction("Auto Layout", self)
        if HAS_QTAWESOME:
            layout_action.setIcon(qta.icon('fa5s.project-diagram', color='#3b82f6'))
        layout_action.triggered.connect(self.auto_layout)
        view_menu.addAction(layout_action)
        
        # Help Menu
        help_menu = menubar.addMenu("Help")
        
        if HAS_PRODUCTION_FEATURES:
            help_action = QAction("Help & Documentation (F1)", self)
            help_action.setShortcut(Qt.Key_F1)
            if HAS_QTAWESOME:
                help_action.setIcon(qta.icon('fa5s.question-circle', color='#3b82f6'))
            help_action.triggered.connect(self.show_help_dialog)
            help_menu.addAction(help_action)
            
            help_menu.addSeparator()
            
            logs_action = QAction("View Logs", self)
            if HAS_QTAWESOME:
                logs_action.setIcon(qta.icon('fa5s.file-alt', color='#3b82f6'))
            logs_action.triggered.connect(self.show_log_viewer)
            help_menu.addAction(logs_action)
            
            help_menu.addSeparator()
        
        about_action = QAction("About", self)
        if HAS_QTAWESOME:
            about_action.setIcon(qta.icon('fa5s.info-circle', color='#3b82f6'))
        about_action.triggered.connect(self.show_about_dialog)
        help_menu.addAction(about_action)
        
        # Tutorial option in Help menu
        if HAS_ONBOARDING:
            help_menu.addSeparator()
            tutorial_action = QAction("Show Tutorial", self)
            if HAS_QTAWESOME:
                tutorial_action.setIcon(qta.icon('fa5s.graduation-cap', color='#3b82f6'))
            tutorial_action.triggered.connect(self.show_onboarding_tutorial)
            help_menu.addAction(tutorial_action)

    def show_onboarding_tutorial(self):
        """Show the first-run onboarding tutorial."""
        if HAS_ONBOARDING:
            show_tutorial(self)

    def show_help_dialog(self):
        """Show help dialog."""
        if HAS_PRODUCTION_FEATURES:
            dialog = HelpDialog(self)
            dialog.exec()
        else:
            QMessageBox.information(self, "Help", "Help system not available.\nInstall production features to enable.")

    def show_log_viewer(self):
        """Show log viewer dialog."""
        if HAS_PRODUCTION_FEATURES and self.logger:
            show_log_viewer(self.logger, self)
        else:
            QMessageBox.information(self, "Logs", "Logging system not available.")

    def show_preferences_dialog(self):
        """Show preferences dialog."""
        if HAS_PRODUCTION_FEATURES and self.config:
            dialog = PreferencesDialog(self.config, self)
            dialog.preferences_changed.connect(self.apply_preferences)
            dialog.exec()
        else:
            QMessageBox.information(self, "Preferences", "Configuration system not available.")

    def apply_preferences(self):
        """Apply changed preferences."""
        if not HAS_PRODUCTION_FEATURES or not self.config:
            return
        
        if self.config.get_auto_save_enabled():
            interval = self.config.get_auto_save_interval() * 1000
            self.autosave_timer.setInterval(interval)
            if not self.autosave_timer.isActive():
                self.autosave_timer.start()
        else:
            self.autosave_timer.stop()
        
        if self.logger:
            self.logger.info("Preferences updated")

    def show_about_dialog(self):
        """Show about dialog."""
        dialog = AboutDialog(self)
        dialog.exec()

    def update_recent_files_menu(self):
        """Update recent files menu."""
        if not HAS_PRODUCTION_FEATURES or not self.config:
            return
        
        if not hasattr(self, 'recent_menu'):
            return
        
        self.recent_menu.clear()
        recent_files = self.config.get_recent_files()
        
        if not recent_files:
            no_recent = QAction("No recent projects", self)
            no_recent.setEnabled(False)
            self.recent_menu.addAction(no_recent)
            return
        
        for file_path in recent_files:
            action = QAction(os.path.basename(file_path), self)
            action.setToolTip(file_path)
            action.triggered.connect(lambda checked=False, path=file_path: self.load_project_file(path))
            self.recent_menu.addAction(action)
        
        self.recent_menu.addSeparator()
        clear_action = QAction("Clear Recent", self)
        clear_action.triggered.connect(self.clear_recent_files)
        self.recent_menu.addAction(clear_action)

    def clear_recent_files(self):
        """Clear recent files list."""
        if HAS_PRODUCTION_FEATURES and self.config:
            self.config.clear_recent_files()
            self.update_recent_files_menu()

    def mark_dirty(self):
        """Mark project as having unsaved changes."""
        self.is_dirty = True
        title = "PDAL Pipeline Builder"
        if self.current_project_path:
            title += f" - {os.path.basename(self.current_project_path)}*"
        else:
            title += " - Unsaved*"
        self.setWindowTitle(title)

    def mark_clean(self):
        """Mark project as saved."""
        self.is_dirty = False
        title = "PDAL Pipeline Builder"
        if self.current_project_path:
            title += f" - {os.path.basename(self.current_project_path)}"
        self.setWindowTitle(title)

    def log_registered_nodes(self):
        """Log all registered nodes for debugging."""
        registered = self.graph.registered_nodes()
        self.log_panel.log(f"Registered {len(registered)} node types:", "#888")
        for node_type in sorted(registered):
            self.log_panel.log(f"  - {node_type}", "#666")

    def show_metadata(self, file_path):
        """Show metadata dialog for a file."""
        try:
            dialog = MetadataDialog(file_path, self)
            dialog.exec()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load metadata:\n{str(e)}")
            self.log_panel.log(f"Error loading metadata: {e}", "red")

    def show_preview(self, file_path):
        """Show advanced data viewer for a file (point clouds, rasters, vectors, meshes)."""
        try:
            if HAS_ENHANCEMENTS:
                preview_window = UniversalDataViewer(file_path, self)
            else:
                preview_window = Preview3DWindow(file_path, self)
            preview_window.show()
            self.other_windows.append(preview_window)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to open preview:\n{str(e)}")
            self.log_panel.log(f"Error opening preview: {e}", "red")

    def show_template_manager(self):
        """Show template manager dialog"""
        from template_editor import TemplateManagerDialog
        dialog = TemplateManagerDialog(self)
        dialog.templates_changed.connect(self.populate_templates)
        dialog.exec()
    
    def edit_template_description(self, template_data):
        """Edit template description"""
        from PySide6.QtWidgets import QInputDialog
        new_desc, ok = QInputDialog.getMultiLineText(
            self, "Edit Description",
            f"Edit description for '{template_data['name']}':",
            template_data.get('description', '')
        )
        
        if ok:
            self.update_user_template(template_data['name'], description=new_desc)
            self.populate_templates()
            self.log_panel.log(f"Updated description for template: {template_data['name']}", "cyan")
    
    def rename_template(self, template_data):
        """Rename a template"""
        from PySide6.QtWidgets import QInputDialog
        new_name, ok = QInputDialog.getText(
            self, "Rename Template",
            "Enter new name:",
            text=template_data['name']
        )
        
        if ok and new_name and new_name != template_data['name']:
            # Check if name already exists
            user_templates = self.load_user_templates()
            if any(t['name'] == new_name for t in user_templates):
                QMessageBox.warning(self, "Error", "A template with this name already exists")
                return
            
            self.update_user_template(template_data['name'], name=new_name)
            self.populate_templates()
            self.log_panel.log(f"Renamed template: {template_data['name']} → {new_name}", "cyan")
    
    def delete_template(self, template_data):
        """Delete a template"""
        reply = QMessageBox.question(
            self, "Delete Template",
            f"Are you sure you want to delete '{template_data['name']}'?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            user_templates = self.load_user_templates()
            user_templates = [t for t in user_templates if t['name'] != template_data['name']]
            self.save_user_templates(user_templates)
            self.populate_templates()
            self.log_panel.log(f"Deleted template: {template_data['name']}", "orange")
    
    def update_user_template(self, template_name, name=None, description=None):
        """Update a user template's properties"""
        user_templates = self.load_user_templates()
        for tmpl in user_templates:
            if tmpl['name'] == template_name:
                if name is not None:
                    tmpl['name'] = name
                if description is not None:
                    tmpl['description'] = description
                break
        self.save_user_templates(user_templates)
    
    def save_user_templates(self, templates):
        """Save user templates to file"""
        import json
        config_dir = os.path.join(os.path.expanduser("~"), ".pdal_pipeline_builder")
        os.makedirs(config_dir, exist_ok=True)
        templates_file = os.path.join(config_dir, "user_templates.json")
        try:
            with open(templates_file, 'w') as f:
                json.dump(templates, f, indent=2)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save templates:\n{str(e)}")
    
    def save_current_pipeline_as_template(self):
        """Save current pipeline as a template"""
        from PySide6.QtWidgets import QInputDialog
        
        # Check if pipeline has nodes
        nodes = self.graph.all_nodes()
        if not nodes:
            QMessageBox.warning(self, "Empty Pipeline", "Cannot save an empty pipeline as a template")
            return
        
        # Ask for template name
        name, ok = QInputDialog.getText(self, "Save as Template", "Enter template name:")
        if not ok or not name:
            return
        
        # Check if name already exists
        user_templates = self.load_user_templates()
        if any(t['name'] == name for t in user_templates):
            reply = QMessageBox.question(
                self, "Template Exists",
                f"A template named '{name}' already exists. Overwrite?",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.No:
                return
            else:
                user_templates = [t for t in user_templates if t['name'] != name]
        
        # Ask for description
        desc, ok = QInputDialog.getText(self, "Template Description", "Enter description (optional):")
        if not ok:
            desc = ""
        
        # Build template structure
        template = {
            "name": name,
            "description": desc,
            "nodes": [],
            "connections": []
        }
        
        # Add nodes
        node_map = {}
        for i, node in enumerate(nodes):
            node_id = f"node_{i}"
            node_map[node.id] = node_id
            
            pos = node.pos()
            props = {}
            for prop_name in node.model.properties.keys():
                try:
                    props[prop_name] = node.get_property(prop_name)
                except:
                    pass
            
            template['nodes'].append({
                "id": node_id,
                "type": node.type_,
                "pos": [pos.x(), pos.y()],
                "props": props
            })
        
        # Add connections
        for node in nodes:
            if node.output_ports():
                for output_port in node.output_ports():
                    for connected_port in output_port.connected_ports():
                        connected_node = connected_port.node()
                        if node.id in node_map and connected_node.id in node_map:
                            template['connections'].append([
                                node_map[node.id],
                                node_map[connected_node.id]
                            ])
        
        # Save template
        user_templates.append(template)
        self.save_user_templates(user_templates)
        self.populate_templates()
        
        QMessageBox.information(self, "Success", f"Template '{name}' saved successfully!")
        self.log_panel.log(f"Saved pipeline as template: {name}", "#4caf50")

    def populate_stages(self):
        """Populate stages library."""
        from config import STAGE_DEFS
        while self.stages_layout.count() > 0:
            child = self.stages_layout.takeAt(0)
            if child.widget(): child.widget().deleteLater()
        
        self.stage_cards = []
        for stage_type, defs in STAGE_DEFS.items():
            category = defs['category']
            unique_class_name = stage_type.replace('.', '_').title().replace('_', '') + 'Node'
            node_identifier = f"{category}.{unique_class_name}"
            
            card = StageCard(node_identifier, defs)
            self.stages_layout.addWidget(card)
            self.stage_cards.append((card, defs))
        self.stages_layout.addStretch()

    def filter_stages(self, search_text):
        """Filter stage cards based on search text."""
        search_text = search_text.lower()
        for card, defs in self.stage_cards:
            matches = (
                search_text in defs['label'].lower() or
                search_text in defs.get('description', '').lower() or
                search_text in defs['category'].lower()
            )
            card.setVisible(matches)

    def populate_templates(self):
        """Populate templates library sorted by usage frequency."""
        while self.template_layout.count() > 0:
            child = self.template_layout.takeAt(0)
            if child.widget(): child.widget().deleteLater()
        
        # Load user templates
        user_templates = self.load_user_templates()
        
        # Combine built-in and user templates
        all_templates = list(TEMPLATES) + user_templates
        
        # Sort by usage frequency if tracker available
        if self.template_tracker:
            all_templates = self.template_tracker.sort_templates(all_templates)
        
        # Track which templates are user-created
        user_template_names = {t['name'] for t in user_templates}
        
        for tmpl in all_templates:
            is_user = tmpl['name'] in user_template_names
            card = TemplateCard(tmpl, is_user_template=is_user)
            card.clicked.connect(self.load_template_logic)
            
            # Connect action buttons for user templates
            if is_user:
                card.edit_requested.connect(self.edit_template_description)
                card.rename_requested.connect(self.rename_template)
                card.delete_requested.connect(self.delete_template)
            
            self.template_layout.insertWidget(self.template_layout.count() - 1, card)
    
    def load_user_templates(self):
        """Load user-created templates from file"""
        import os
        import json
        config_dir = os.path.join(os.path.expanduser("~"), ".pdal_pipeline_builder")
        templates_file = os.path.join(config_dir, "user_templates.json")
        
        if os.path.exists(templates_file):
            try:
                with open(templates_file, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []

    def load_template_logic(self, tmpl):
        """Load a template into the graph."""
        if QMessageBox.question(self, "Load", f"Load '{tmpl['name']}'?", QMessageBox.Yes|QMessageBox.No) != QMessageBox.Yes: 
            return
        
        if self.template_tracker:
            self.template_tracker.record_usage(tmpl['name'])
            self.populate_templates()
        
        self.graph.clear_session()
        node_map = {}
        for n_def in tmpl['nodes']:
            try:
                node = self.graph.create_node(n_def['type'], pos=n_def.get('pos', [0,0]))
                for k, v in n_def.get('props', {}).items():
                    if node.has_property(k): node.set_property(k, v)
                node_map[n_def['id']] = node
            except Exception as e: 
                self.log_panel.log(f"Error creating node: {e}", "red")
        for src, dst in tmpl['connections']:
            if src in node_map and dst in node_map:
                s, d = node_map[src], node_map[dst]
                if s.output_ports() and d.input_ports(): 
                    s.output_ports()[0].connect_to(d.input_ports()[0])
        self.graph.auto_layout_nodes()
        self.log_panel.log(f"Loaded template: {tmpl['name']}", "cyan")
        self.mark_dirty()
        self.fit_view()

    def load_template_by_name(self, template_name):
        """Load a template by name (used by welcome screen)."""
        from config import TEMPLATES
        for tmpl in TEMPLATES:
            if tmpl['name'] == template_name:
                # Load without confirmation dialog
                if self.template_tracker:
                    self.template_tracker.record_usage(tmpl['name'])
                    self.populate_templates()
                
                self.graph.clear_session()
                node_map = {}
                for n_def in tmpl['nodes']:
                    try:
                        node = self.graph.create_node(n_def['type'], pos=n_def.get('pos', [0,0]))
                        for k, v in n_def.get('props', {}).items():
                            if node.has_property(k): node.set_property(k, v)
                        node_map[n_def['id']] = node
                    except Exception as e: 
                        self.log_panel.log(f"Error creating node: {e}", "red")
                for src, dst in tmpl['connections']:
                    if src in node_map and dst in node_map:
                        s, d = node_map[src], node_map[dst]
                        if s.output_ports() and d.input_ports(): 
                            s.output_ports()[0].connect_to(d.input_ports()[0])
                self.graph.auto_layout_nodes()
                self.log_panel.log(f"Loaded template: {tmpl['name']}", "cyan")
                self.mark_dirty()
                self.fit_view()
                return
        
        self.log_panel.log(f"Template not found: {template_name}", "red")

    def connect_actions(self):
        self.navbar.btn_converter.clicked.connect(self.open_converter_dialog)
        self.navbar.btn_export.clicked.connect(self.export_json)
        self.navbar.btn_run.clicked.connect(self.run_pipeline)
        self.navbar.btn_stop.clicked.connect(self.stop_pipeline)
        self.navbar.btn_batch.clicked.connect(self.open_batch_dialog)
        
        self.canvas_toolbar.btn_undo.clicked.connect(self.graph.undo_stack().undo)
        self.canvas_toolbar.btn_redo.clicked.connect(self.graph.undo_stack().redo)
        self.canvas_toolbar.btn_fit.clicked.connect(self.fit_view)
        self.canvas_toolbar.btn_layout.clicked.connect(self.auto_layout)
        self.canvas_toolbar.btn_clear.clicked.connect(self.clear_all)

    def open_converter_dialog(self):
        """Open quick converter dialog"""
        dialog = QuickConverterDialog(self)
        dialog.exec()

    def open_batch_dialog(self):
        # 1. Generate Template
        json_str, error = PipelineGenerator(self.graph).generate_json(batch_mode=True)
        if error:
            return QMessageBox.critical(self, "Pipeline Error", f"Cannot start batch:\n{error}")
        
        # 2. Check for Placeholder
        if "INPUT_FILE" not in json_str:
             return QMessageBox.warning(self, "Batch Error", "The pipeline does not contain an 'INPUT_FILE' placeholder.\nPlease add a Reader (like LAS Reader) to your graph.")

        # 3. Launch Dialog
        dialog = BatchProcessDialog(self)
        dialog.btn_run.clicked.connect(lambda: self.start_batch_run(dialog, json_str))
        dialog.exec()

    def start_batch_run(self, dialog, json_template):
        input_dir = dialog.in_edit.text()
        output_dir = dialog.out_edit.text()
        
        if not os.path.exists(input_dir) or not os.path.exists(output_dir):
            dialog.log_area.append("[Error] Invalid Input or Output directory.")
            return
            
        # Find files
        files = []
        for ext in ['*.las', '*.laz', '*.e57']:
            files.extend(glob.glob(os.path.join(input_dir, ext)))
            
        if not files:
            dialog.log_area.append("[Error] No supported files found in input directory.")
            return
            
        dialog.log_area.append(f"Starting batch on {len(files)} files...")
        dialog.btn_run.setDisabled(True)
        
        # Start Worker
        self.batch_worker = BatchWorker(json_template, files, output_dir)
        self.batch_worker.progress.connect(lambda p, m: self.update_batch_ui(dialog, p, m))
        self.batch_worker.finished.connect(lambda: self.finish_batch(dialog))
        self.batch_worker.start()

    def update_batch_ui(self, dialog, percent, msg):
        dialog.pbar.setValue(percent)
        if msg: dialog.log_area.append(msg)

    def finish_batch(self, dialog):
        dialog.btn_run.setDisabled(False)
        dialog.log_area.append("Batch Processing Finished.")
        QMessageBox.information(dialog, "Complete", "Batch processing has finished.")

    def auto_save(self):
        if self.is_dirty:
            try:
                self.graph.save_session("autosave.json")
                self.log_panel.log("Autosaved project to autosave.json", "#666")
            except Exception as e:
                self.log_panel.log(f"Autosave failed: {e}", "red")

    def on_node_dropped(self, mime_data, pos):
        # Get visible area of the canvas
        viewer = self.graph.viewer()
        visible_rect = viewer.mapToScene(viewer.viewport().rect()).boundingRect()
        
        # Use drop position if provided, otherwise center of visible area
        if pos:
            scene_pos = viewer.mapToScene(pos)
            x, y = scene_pos.x(), scene_pos.y()
            # Ensure position is within visible bounds
            x = max(visible_rect.left() + 50, min(x, visible_rect.right() - 150))
            y = max(visible_rect.top() + 50, min(y, visible_rect.bottom() - 100))
        else:
            # Default to center of visible area
            x = visible_rect.center().x()
            y = visible_rect.center().y()

        # 1. OS File Drops
        if mime_data.hasUrls():
            for url in mime_data.urls():
                file_path = url.toLocalFile()
                ext = QFileInfo(file_path).suffix().lower()
                
                node_type = None
                if ext in ['las', 'laz']: node_type = 'Readers.ReadersLasNode'
                elif ext == 'e57': node_type = 'Readers.ReadersE57Node'
                elif ext == 'ply': node_type = 'Readers.ReadersPlyNode'
                
                if node_type:
                    try:
                        node = self.graph.create_node(node_type, pos=[x, y])
                        node.set_property('filename', file_path)
                        self.log_panel.log(f"Imported file: {file_path}", "#4caf50")
                        x += 40; y += 40
                    except Exception as e:
                        self.log_panel.log(f"Error importing file: {e}", "red")
            return

        # 2. Internal Drops
        node_id = mime_data.text()
        if not node_id and mime_data.hasFormat('application/x-node-graph-qt/node-factory'):
            data = mime_data.data('application/x-node-graph-qt/node-factory')
            node_id = str(data, 'utf-8')
            
        if node_id:
            try:
                node = self.graph.create_node(node_id, pos=[x, y])
                self.log_panel.log(f"Created node: {node_id}", "#4caf50")
            except Exception as e:
                self.log_panel.log(f"Error creating node: {e}", "red")

    def update_live_preview(self, *args):
        """Update all views when graph changes."""
        json_str, error = PipelineGenerator(self.graph).generate_json()
        if not error:
            if hasattr(self, 'json_editor'):
                self.json_editor.update_json(json_str)
            # Update table viewer if on that tab
            if hasattr(self, 'table_viewer') and self.tabs.currentIndex() == 2:
                self.update_table_view()
        else:
            if hasattr(self, 'json_editor'):
                self.json_editor.update_json(f"// Invalid Pipeline:\n// {error}")

    def on_node_created_wrapper(self, node):
        self.mark_dirty()
        self.setup_port_tooltips(node)
        self.update_live_preview()

    def setup_port_tooltips(self, node):
        for name, port in node.inputs().items():
            if hasattr(port, 'view'): port.view.setToolTip("Input: Point Cloud")
        for name, port in node.outputs().items():
            if hasattr(port, 'view'): port.view.setToolTip("Output: Point Cloud")
    
    def on_tab_changed(self, index):
        """Update view when tab changes."""
        if index == 1:  # JSON tab
            self.update_json_view()
        elif index == 2:  # Table tab
            self.update_table_view()
    
    def update_json_view(self):
        """Update JSON editor from graph."""
        json_str, error = PipelineGenerator(self.graph).generate_json()
        if not error:
            self.json_editor.update_json(json_str)
        else:
            self.json_editor.update_json(f'// Error: {error}')
    
    def update_table_view(self):
        """Update table viewer from graph."""
        self.table_viewer.update_from_graph(self.graph)
    
    def apply_json_to_graph(self, json_str):
        """Apply JSON changes to graph (bidirectional sync)."""
        try:
            pipeline_data = json.loads(json_str)
            
            # Validate it's a pipeline array
            if not isinstance(pipeline_data, list):
                QMessageBox.warning(self, "Invalid Format", "Pipeline JSON must be an array of stages")
                return
            
            # Clear existing graph
            for node in list(self.graph.all_nodes()):
                self.graph.delete_node(node)
            
            # Rebuild graph from JSON
            x_pos = 0
            prev_node = None
            
            for stage_data in pipeline_data:
                if not isinstance(stage_data, dict) or 'type' not in stage_data:
                    continue
                
                stage_type = stage_data['type']
                
                # Convert PDAL type to node identifier
                # e.g., 'readers.las' -> 'Readers.ReadersLasNode'
                # e.g., 'filters.outlier' -> 'Filters.FiltersOutlierNode'
                # e.g., 'writers.las' -> 'Writers.WritersLasNode'
                parts = stage_type.split('.')
                if len(parts) != 2:
                    self.log_panel.log(f"Invalid stage type: {stage_type}", "red")
                    continue
                
                category = parts[0].capitalize()  # readers -> Readers
                stage_name = parts[1]  # las, outlier, etc.
                
                # Build the node class name
                unique_class_name = stage_type.replace('.', '_').title().replace('_', '') + 'Node'
                node_identifier = f"{category}.{unique_class_name}"
                
                try:
                    # Create the node at visible position
                    viewer = self.graph.viewer()
                    visible_rect = viewer.mapToScene(viewer.viewport().rect()).boundingRect()
                    start_x = visible_rect.center().x() - (len(pipeline_data) * 150)
                    start_y = visible_rect.center().y()
                    node = self.graph.create_node(node_identifier, pos=[start_x + x_pos, start_y])
                    
                    # Set properties from JSON
                    for key, value in stage_data.items():
                        if key != 'type':
                            try:
                                if node.has_property(key):
                                    node.set_property(key, value)
                            except Exception as prop_error:
                                self.log_panel.log(f"Could not set {key}={value}: {prop_error}", "orange")
                    
                    # Connect to previous node
                    if prev_node and node.input_ports() and prev_node.output_ports():
                        prev_node.output_ports()[0].connect_to(node.input_ports()[0])
                    
                    prev_node = node
                    x_pos += 300
                    
                except Exception as node_error:
                    self.log_panel.log(f"Could not create node {node_identifier}: {node_error}", "red")
            
            # Update all views
            self.update_table_view()
            self.mark_dirty()
            self.fit_view()
            
            QMessageBox.information(self, "Success", f"Pipeline updated from JSON\n{len(self.graph.all_nodes())} stages created")
            
        except json.JSONDecodeError as e:
            QMessageBox.warning(self, "JSON Error", f"Invalid JSON: {str(e)}")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to apply JSON: {str(e)}\n\nCheck System Logs for details")
            if self.logger:
                self.logger.error(f"apply_json_to_graph failed: {e}")
    
    def on_table_stage_selected(self, node_id):
        """Handle stage selection from table viewer."""
        for node in self.graph.all_nodes():
            if node.id == node_id:
                self.graph.clear_selection()
                node.set_selected(True)
                # Switch to canvas tab to show selection
                self.tabs.setCurrentIndex(0)
                # Center view on selected node
                self.graph.fit_to_selection()
                break
    
    def add_suggested_node(self, node_type: str):
        """Add a suggested node to the pipeline."""
        if not node_type:
            return
        # Convert node_type to the registered node identifier format
        # e.g., 'filters.smrf' -> 'Filters.FiltersSmrfNode'
        parts = node_type.split('.')
        if len(parts) == 2:
            category = parts[0].capitalize()
            unique_class_name = node_type.replace('.', '_').title().replace('_', '') + 'Node'
            full_identifier = f"{category}.{unique_class_name}"
            
            try:
                # Get cursor position or center of visible area
                viewer = self.graph.viewer()
                cursor_pos = viewer.mapFromGlobal(QCursor.pos())
                
                # Check if cursor is within the viewer's viewport
                if viewer.viewport().rect().contains(cursor_pos):
                    # Cursor is over the canvas - use cursor position
                    scene_pos = viewer.mapToScene(cursor_pos)
                else:
                    # Cursor is outside canvas - use center of visible area
                    center = viewer.viewport().rect().center()
                    scene_pos = viewer.mapToScene(center)
                
                # Create node at calculated position
                node = self.graph.create_node(full_identifier, pos=[scene_pos.x(), scene_pos.y()])
                self.log_panel.log(f"Added suggested node: {node_type}", "#4caf50")
                
                if self.logger:
                    self.logger.info(f"Smart suggestion accepted: {node_type}")
            except Exception as e:
                self.log_panel.log(f"Error adding node: {e}", "red")
                if self.logger:
                    self.logger.error(f"Failed to add suggested node {node_type}: {e}")

    def animate_flow_step(self):
        """Animate flowing particles along pipeline connections"""
        self.flow_state = not self.flow_state
        
        # Update all pipe connections to show animated flow
        for pipe in self.graph.viewer().all_pipes():
            try:
                # Get the pipe's pen and create animated dash pattern
                pen = pipe.pen()
                
                # Create animated dashed line effect
                if self.flow_state:
                    # Dash pattern: [dash_length, gap_length]
                    pen.setDashPattern([8, 4])
                else:
                    pen.setDashPattern([4, 8])
                
                # Make the line slightly thicker and brighter during animation
                pen.setWidth(3)
                pen.setColor(QColor(100, 180, 255))  # Bright blue
                pipe.setPen(pen)
            except:
                pass

    def start_flow_animation(self):
        """Start the animated flow effect on pipeline connections"""
        for node in self.graph.all_nodes():
            if hasattr(node, 'set_status'): node.set_status('running')
        
        # Add subtle border to indicate running state
        self.setStyleSheet("""QMainWindow { background-color: #121212; border: 2px solid #FFA500; }""")
        
        # Start the flow animation timer
        self.flow_timer.start()

    def stop_flow_animation(self, success):
        """Stop the animated flow effect and restore normal appearance"""
        # Stop the flow animation timer
        self.flow_timer.stop()
        
        # Restore normal pipe appearance
        for pipe in self.graph.viewer().all_pipes():
            try:
                pen = pipe.pen()
                pen.setDashPattern([])  # Solid line
                pen.setWidth(2)  # Normal width
                pen.setColor(QColor(175, 110, 40))  # Original orange color
                pipe.setPen(pen)
            except:
                pass
        
        # Re-apply ParaView theme to clear border
        apply_paraview_theme(QApplication.instance())
        status = 'success' if success else 'error'
        for node in self.graph.all_nodes():
            if hasattr(node, 'set_status'): node.set_status(status)
        # Stop connection flow animation
        if hasattr(self, 'graph_enhancer'):
            self.graph_enhancer.stop_flow_animation()

    def fit_view(self):
        nodes = self.graph.all_nodes()
        if not nodes: return
        self.graph.select_all()
        self.graph.fit_to_selection()
        self.graph.clear_selection()

    def setup_shortcuts(self):
        QShortcut(QKeySequence(Qt.Key_Delete), self).activated.connect(self.delete_selection)
        QShortcut(QKeySequence(Qt.Key_F), self).activated.connect(self.fit_view)

    def on_node_selection_changed(self, nodes):
        self.props_panel.load_node(nodes[0] if nodes else None)
        
        # Update smart suggestions based on selection
        if HAS_PRODUCTION_FEATURES and self.suggestion_engine and nodes:
            selected_node = nodes[0]
            node_type = selected_node.type_.replace('Node', '').replace('Readers', 'readers').replace('Filters', 'filters').replace('Writers', 'writers')
            
            # Get all nodes for context
            all_nodes = [{'id': n.id, 'type': n.type_} for n in self.graph.all_nodes()]
            
            # Get suggestions
            suggestions = self.suggestion_engine.suggest_next_nodes(node_type, all_nodes)
            
            # Update suggestions panel
            if hasattr(self, 'suggestions_panel'):
                self.suggestions_panel.update_suggestions(suggestions)

    def delete_selection(self):
        nodes = self.graph.selected_nodes()
        if nodes: 
            self.graph.delete_nodes(nodes)
            self.log_panel.log(f"Deleted {len(nodes)} nodes.", "white")

    def clear_all(self):
        if QMessageBox.question(self, "Clear", "Clear pipeline?", QMessageBox.Yes|QMessageBox.No) == QMessageBox.Yes:
            self.graph.clear_session()
            self.mark_clean()

    def open_new_window(self):
        new_win = PdalApp()
        new_win.show()
        self.other_windows.append(new_win)

    def auto_layout(self): 
        self.graph.auto_layout_nodes()
        self.fit_view()
    
    def save_project(self):
        f, _ = QFileDialog.getSaveFileName(self, "Save", "", "JSON (*.json)")
        if f: 
            self.graph.save_session(f)
            self.current_project_path = f
            self.mark_clean()
            
            # Add to recent files
            if HAS_PRODUCTION_FEATURES and self.config:
                self.config.add_recent_file(f)
                self.update_recent_files_menu()
            
            if self.logger:
                self.logger.info(f"Project saved: {f}")
            
            try:
                from welcome_screen import WelcomeScreen
                welcome = WelcomeScreen()
                node_count = len(self.graph.all_nodes())
                welcome.save_recent_project(f, node_count)
            except:
                pass
    
    def load_project(self):
        f, _ = QFileDialog.getOpenFileName(self, "Load", "", "JSON (*.json)")
        if f:
            self.load_project_file(f)
    
    def load_project_file(self, file_path):
        """Load a project from file path"""
        try:
            self.graph.clear_session()
            self.graph.load_session(file_path)
            self.current_project_path = file_path
            self.mark_clean()
            self.fit_view()
            
            # Save to recent projects
            if HAS_PRODUCTION_FEATURES and self.config:
                self.config.add_recent_file(file_path)
                self.update_recent_files_menu()
                if self.logger:
                    self.logger.info(f"Loaded project: {file_path}")
            
            try:
                from welcome_screen import WelcomeScreen
                welcome = WelcomeScreen()
                node_count = len(self.graph.all_nodes())
                welcome.save_recent_project(file_path, node_count)
            except:
                pass
            
            self.log_panel.log(f"Loaded project: {file_path}", "#4caf50")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load project:\n{str(e)}")
            self.log_panel.log(f"Error loading project: {e}", "red")
            if HAS_PRODUCTION_FEATURES and self.logger:
                self.logger.error(f"Failed to load project: {e}")
    
    def export_json(self):
        json_str, error = PipelineGenerator(self.graph).generate_json()
        if error: return QMessageBox.critical(self, "Error", error)
        f, _ = QFileDialog.getSaveFileName(self, "Export", "pipeline.json", "JSON (*.json)")
        if f: 
            with open(f, 'w') as file: file.write(json_str)

    def run_pipeline(self):
        json_str, error = PipelineGenerator(self.graph).generate_json()
        if error: 
            QMessageBox.critical(self, "Error", error)
            for node in self.graph.all_nodes():
                if hasattr(node, 'set_status'): node.set_status('error')
            return

        import tempfile
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix='.json', mode='w', encoding='utf-8')
        tmp.write(json_str)
        tmp.close()
        
        # DEBUG: Save pipeline for inspection
        try:
            import shutil
            debug_path = os.path.join(os.path.dirname(__file__), 'last_pipeline_debug.json')
            shutil.copy(tmp.name, debug_path)
            self.log_panel.log(f"Pipeline saved to: {debug_path}", "#888")
        except:
            pass
        
        self.start_flow_animation()
        
        # Create worker with pipeline JSON for detailed progress
        self.worker = PdalWorker(['pdal', 'pipeline', tmp.name], parent=self, pipeline_json=json_str)
        self.worker.progress.connect(self.on_pipeline_progress)
        self.worker.finished.connect(lambda m, s: self.on_execution_finished(m, s, tmp.name))
        self.worker.start()
        
        # Show stop button, hide run button
        self.navbar.btn_run.setVisible(False)
        self.navbar.btn_stop.setVisible(True)
        
        # Block interaction during run
        self.graph_widget.setDisabled(True)

    def on_pipeline_progress(self, message, color):
        """Handle real-time progress updates from pipeline execution."""
        self.log_panel.log(message, color)

    def stop_pipeline(self):
        """Stop the currently running pipeline."""
        if self.worker and self.worker.isRunning():
            self.log_panel.log("[!] Stopping pipeline...", "#ff9800")
            self.worker.kill()
            self.worker.wait()
            self.log_panel.log("[X] Pipeline stopped by user", "#f44336")
            self.stop_flow_animation(False)
            self.graph_widget.setDisabled(False)
            # Restore button visibility
            self.navbar.btn_run.setVisible(True)
            self.navbar.btn_stop.setVisible(False)

    def on_execution_finished(self, msg, success, tmp):
        try: os.unlink(tmp)
        except: pass
        
        self.stop_flow_animation(success)
        self.graph_widget.setDisabled(False)
        
        # Restore button visibility
        self.navbar.btn_run.setVisible(True)
        self.navbar.btn_stop.setVisible(False)
        
        if msg and msg.strip():
            self.log_panel.log(msg, "#00ff00" if success else "#ff4d4d")

    def closeEvent(self, event: QCloseEvent):
        """Handle window close event with state saving."""
        # Save window state if production features available
        if HAS_PRODUCTION_FEATURES and self.config:
            self.config.save_window_geometry("MainWindow", self.saveGeometry())
            self.config.save_window_state("MainWindow", self.saveState())
            if self.logger:
                self.logger.info("Window state saved")
                self.logger.info("Application closed")
        
        # Check for unsaved changes
        if self.is_dirty:
            reply = QMessageBox.question(
                self, "Unsaved Changes",
                "You have unsaved changes. Do you want to save before quitting?",
                QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel
            )
            
            if reply == QMessageBox.Save:
                self.save_project()
                event.accept()
            elif reply == QMessageBox.Discard:
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()

if __name__ == '__main__':
    setup_geo_environment()
    app = QApplication(sys.argv)
    
    # Set application icon
    icon_path = os.path.join(os.path.dirname(__file__), 'logo.ico')
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))
    
    apply_paraview_theme(app)  # Use ParaView theme
    
    # Show splash screen
    from splash import ModernSplashScreen
    from welcome_screen import WelcomeScreen
    
    splash = ModernSplashScreen()
    splash.show()
    app.processEvents()
    
    # Start loading
    splash.start_loading()
    
    # Global window reference
    main_window = None
    welcome_shown = False
    
    # Wait for splash to finish, then show welcome screen
    def on_splash_finished():
        global main_window, welcome_shown
        
        # Prevent duplicate welcome screens
        if welcome_shown:
            return
        welcome_shown = True
        
        splash.close()
        splash.deleteLater()
        
        # Show welcome screen
        welcome = WelcomeScreen()
        
        # Handle new project
        def on_new_project():
            global main_window
            welcome.close()
            main_window = PdalApp()
            main_window.showMaximized()
        
        # Handle project selected
        def on_project_selected(project_path):
            global main_window
            welcome.close()
            main_window = PdalApp(project_path=project_path)
            main_window.showMaximized()
        
        # Handle template selected
        def on_template_selected(template_name):
            global main_window
            welcome.close()
            main_window = PdalApp()
            main_window.showMaximized()
            # Load the template after window is shown
            QTimer.singleShot(100, lambda: main_window.load_template_by_name(template_name))
        
        welcome.new_project_requested.connect(on_new_project)
        welcome.project_selected.connect(on_project_selected)
        welcome.template_selected.connect(on_template_selected)
        
        result = welcome.exec()
        
        # Only create window if user didn't close/reject
        if result == 0 and main_window is None:
            # User closed without selecting - exit app
            app.quit()
    
    splash.worker.finished.connect(on_splash_finished)
    
    sys.exit(app.exec())