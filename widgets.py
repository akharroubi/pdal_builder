"""
PDAL Pipeline Designer - Core Widgets

This module contains the core UI widgets used throughout the application:
- LogWidget: Console/log output display
- PropertiesPanel: Node property editor
- TemplateCard: Template display cards
- StageCard: Draggable stage cards for the palette
- Preview3DWindow: 3D point cloud visualization
- MetadataDialog: File metadata viewer

Author: PDAL Pipeline Designer Team
License: MIT
"""

import sys
import json
import subprocess
import os
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QFormLayout, QLineEdit, QCheckBox, 
    QComboBox, QLabel, QTextEdit, QFileDialog, QPushButton, 
    QHBoxLayout, QDockWidget, QSpinBox, QDoubleSpinBox, QFrame,
    QSizePolicy, QApplication, QDialog, QToolTip
)
from PySide6.QtCore import Qt, Signal, QMimeData, QPoint, QThread, QByteArray
from PySide6.QtGui import QCursor, QColor, QPalette, QDrag, QPixmap, QPainter
from config import STAGE_DEFS

# --- PYVISTA INTEGRATION ---
try:
    import pyvista as pv
    from pyvistaqt import QtInteractor
    import vtk 
    
    # Suppress VTK output window and console errors on Windows
    pv.global_theme.show_edges = False
    vtk.vtkObject.GlobalWarningDisplayOff() 
    
    HAS_PYVISTA = True
except ImportError:
    HAS_PYVISTA = False

# --- LASPY INTEGRATION ---
try:
    import laspy
    import numpy as np
    HAS_LASPY = True
except ImportError:
    HAS_LASPY = False

class LogWidget(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header bar with controls
        header = QFrame()
        header.setFixedHeight(32)
        header.setStyleSheet("""
            QFrame { 
                background: linear-gradient(to bottom, #2a2a2a, #252525);
                border-bottom: 1px solid #333;
            }
        """)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(10, 0, 10, 0)
        
        title = QLabel("Console Output")
        title.setStyleSheet("color: #888; font-weight: bold; font-size: 11px;")
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        self.btn_clear = QPushButton("Clear")
        self.btn_clear.setFixedSize(50, 22)
        self.btn_clear.setStyleSheet("""
            QPushButton { 
                background: #333; 
                color: #888; 
                border: 1px solid #444; 
                border-radius: 3px; 
                font-size: 10px;
            }
            QPushButton:hover { background: #444; color: #fff; }
        """)
        self.btn_clear.clicked.connect(self.clear_log)
        header_layout.addWidget(self.btn_clear)
        
        layout.addWidget(header)
        
        self.text_edit = QTextEdit()
        self.text_edit.setReadOnly(True)
        self.text_edit.setStyleSheet("""
            QTextEdit { 
                background-color: #0d1117; 
                color: #c9d1d9; 
                font-family: 'JetBrains Mono', 'Fira Code', 'Consolas', monospace; 
                font-size: 12px; 
                border: none; 
                padding: 10px;
                line-height: 1.5;
            }
        """)
        layout.addWidget(self.text_edit)
        self.setLayout(layout)
        
        # Welcome message
        self.log("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━", "#444")
        self.log("  PDAL Pipeline Builder v1.0.0", "#3b82f6")
        self.log("  Ready to process point clouds", "#666")
        self.log("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━", "#444")

    def log(self, message, color="#c9d1d9"):
        # Escape HTML but preserve our formatting
        safe_msg = message.replace("<", "&lt;").replace(">", "&gt;")
        self.text_edit.append(f'<span style="color:{color}; white-space: pre;">{safe_msg}</span>')
        # Auto-scroll to bottom
        scrollbar = self.text_edit.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def clear_log(self):
        self.text_edit.clear()
        self.log("Console cleared.", "#666")

# --- METADATA INSPECTOR ---
class MetadataWorker(QThread):
    finished = Signal(dict)
    error = Signal(str)

    def __init__(self, filename):
        super().__init__()
        self.filename = filename

    def run(self):
        try:
            startupinfo = None
            if os.name == 'nt':
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            result = subprocess.run(
                ['pdal', 'info', '--summary', self.filename],
                capture_output=True, text=True, encoding='utf-8', errors='replace', startupinfo=startupinfo
            )
            if result.returncode == 0:
                data = json.loads(result.stdout)
                self.finished.emit(data)
            else:
                self.error.emit(result.stderr)
        except Exception as e:
            self.error.emit(str(e))

class MetadataDialog(QDialog):
    def __init__(self, filename, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Metadata: {os.path.basename(filename)}")
        self.resize(600, 500)
        self.setStyleSheet("background-color: #2b2b2b; color: white;")
        self.full_data = None
        self.showing_full = False
        
        # Center on screen
        if parent:
            parent_geo = parent.geometry()
            self.move(parent_geo.center() - self.rect().center())
        else:
            from PySide6.QtGui import QGuiApplication
            screen = QGuiApplication.primaryScreen().geometry()
            self.move(screen.center() - self.rect().center())
        
        main_layout = QVBoxLayout()
        self.setLayout(main_layout)
        
        # Summary section
        self.summary_widget = QWidget()
        summary_layout = QVBoxLayout(self.summary_widget)
        summary_layout.setContentsMargins(0, 0, 0, 0)
        
        self.summary_label = QLabel("Loading...")
        self.summary_label.setStyleSheet("""
            font-family: Consolas;
            background: #1e1e1e;
            color: #4caf50;
            border: 1px solid #3d3d3d;
            border-radius: 4px;
            padding: 12px;
        """)
        self.summary_label.setWordWrap(True)
        summary_layout.addWidget(self.summary_label)
        main_layout.addWidget(self.summary_widget)
        
        # Full details section (hidden by default)
        self.details_widget = QWidget()
        self.details_widget.setVisible(False)
        details_layout = QVBoxLayout(self.details_widget)
        details_layout.setContentsMargins(0, 0, 0, 0)
        
        self.text_area = QTextEdit()
        self.text_area.setReadOnly(True)
        self.text_area.setStyleSheet("""
            font-family: Consolas; 
            background: #1e1e1e; 
            color: #4caf50;
            border: 1px solid #3d3d3d;
            border-radius: 4px;
        """)
        details_layout.addWidget(self.text_area)
        main_layout.addWidget(self.details_widget)
        
        # Button row
        btn_layout = QHBoxLayout()
        self.more_btn = QPushButton("Show More...")
        self.more_btn.setStyleSheet("""
            QPushButton { background: #3b82f6; color: white; border: none; padding: 8px 16px; border-radius: 4px; }
            QPushButton:hover { background: #2563eb; }
        """)
        self.more_btn.clicked.connect(self.toggle_details)
        self.more_btn.setEnabled(False)
        btn_layout.addStretch()
        btn_layout.addWidget(self.more_btn)
        main_layout.addLayout(btn_layout)
        
        self.status = QLabel("Loading metadata...")
        self.status.setStyleSheet("color: #aaa; font-style: italic;")
        main_layout.addWidget(self.status)

        self.worker = MetadataWorker(filename)
        self.worker.finished.connect(self.on_success)
        self.worker.error.connect(self.on_error)
        self.worker.start()

    def toggle_details(self):
        self.showing_full = not self.showing_full
        self.details_widget.setVisible(self.showing_full)
        self.summary_widget.setVisible(not self.showing_full)
        self.more_btn.setText("Show Less" if self.showing_full else "Show More...")
        self.resize(700 if self.showing_full else 500, 500 if self.showing_full else 400)

    def on_success(self, data):
        self.status.setText("Done.")
        self.full_data = data
        self.more_btn.setEnabled(True)
        
        # Extract key summary info
        summary_lines = []
        if 'summary' in data:
            s = data['summary']
            if 'bounds' in s:
                b = s['bounds']
                summary_lines.append(f"Bounds: X[{b.get('minx', 'N/A'):.2f} - {b.get('maxx', 'N/A'):.2f}]")
                summary_lines.append(f"        Y[{b.get('miny', 'N/A'):.2f} - {b.get('maxy', 'N/A'):.2f}]")
                summary_lines.append(f"        Z[{b.get('minz', 'N/A'):.2f} - {b.get('maxz', 'N/A'):.2f}]")
            if 'num_points' in s:
                summary_lines.append(f"Points: {s['num_points']:,}")
            if 'srs' in s and s['srs']:
                srs = s['srs']
                if 'horizontal' in srs:
                    summary_lines.append(f"CRS: {srs['horizontal'][:50]}...")
        
        if not summary_lines:
            # Fallback: show first few keys
            for key in list(data.keys())[:5]:
                val = str(data[key])[:60]
                summary_lines.append(f"{key}: {val}")
        
        self.summary_label.setText("\n".join(summary_lines) if summary_lines else "No summary available")
        self.text_area.setText(json.dumps(data, indent=2))

    def on_error(self, err):
        self.status.setText("Error loading metadata.")
        self.summary_label.setText(f"Error:\n{err}")

# --- 3D PREVIEW WINDOW ---
class Preview3DWindow(QDialog):
    def __init__(self, filename, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"3D Preview: {os.path.basename(filename)}")
        self.resize(900, 650)
        self.setStyleSheet("background-color: #2b2b2b; color: white;")
        
        # Center on screen
        if parent:
            parent_geo = parent.geometry()
            self.move(parent_geo.center() - self.rect().center())
        else:
            from PySide6.QtGui import QGuiApplication
            screen = QGuiApplication.primaryScreen().geometry()
            self.move(screen.center() - self.rect().center())
        
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        if not HAS_PYVISTA:
            self.layout.addWidget(QLabel("PyVista not installed. Run 'pip install pyvista pyvistaqt'."))
            return

        # --- Controls ---
        controls_layout = QHBoxLayout()
        controls_layout.setContentsMargins(5, 5, 5, 5)
        
        # Rendering Mode Selector
        controls_layout.addWidget(QLabel("Render Mode:"))
        self.render_mode_selector = QComboBox()
        self.render_mode_selector.setMinimumWidth(120)
        self.render_mode_selector.setStyleSheet("background: #3d3d3d; border: 1px solid #555; padding: 2px;")
        self.render_mode_selector.addItems(["Points", "Wireframe", "Surface"])
        self.render_mode_selector.setCurrentText("Points")
        self.render_mode_selector.currentTextChanged.connect(self.change_render_mode)
        controls_layout.addWidget(self.render_mode_selector)
        
        controls_layout.addWidget(QLabel("  Color By:"))
        self.scalar_selector = QComboBox()
        self.scalar_selector.setMinimumWidth(150)
        self.scalar_selector.setStyleSheet("background: #3d3d3d; border: 1px solid #555; padding: 2px;")
        self.scalar_selector.currentTextChanged.connect(self.change_scalar_field)
        controls_layout.addWidget(self.scalar_selector)
        
        self.edl_checkbox = QCheckBox("Enable EDL (Eye Dome Lighting)")
        self.edl_checkbox.setChecked(True)
        self.edl_checkbox.stateChanged.connect(self.toggle_edl)
        controls_layout.addWidget(self.edl_checkbox)
        
        controls_layout.addStretch()
        
        # Fullscreen button
        fullscreen_btn = QPushButton(" Fullscreen")
        fullscreen_btn.setStyleSheet("background: #3b82f6; color: white; padding: 4px 12px; border-radius: 3px;")
        fullscreen_btn.clicked.connect(self.toggle_fullscreen)
        controls_layout.addWidget(fullscreen_btn)
        
        self.layout.addLayout(controls_layout)

        # Setup Plotter
        self.plotter = QtInteractor(self)
        self.layout.addWidget(self.plotter.interactor)
        
        self.mesh = None
        self.actor = None
        self.current_render_mode = "Points"  # Track current rendering mode
        
        self.load_data(filename)

    def load_data(self, filename):
        try:
            self.plotter.clear()
            self.plotter.add_text(f"Loading {os.path.basename(filename)}...", position='upper_left', font_size=14, color='white')
            
            # Load Data
            try:
                self.mesh = pv.read(filename)
            except Exception as e1:
                if HAS_LASPY and (filename.lower().endswith('.las') or filename.lower().endswith('.laz')):
                    with laspy.open(filename) as f:
                        las = f.read()
                        points = np.vstack((las.x, las.y, las.z)).transpose()
                        self.mesh = pv.PolyData(points)
                        if hasattr(las, 'intensity'): self.mesh.point_data['Intensity'] = las.intensity
                        if hasattr(las, 'classification'): self.mesh.point_data['Classification'] = las.classification
                        for dim in ['Red', 'Green', 'Blue', 'ReturnNumber', 'NumberOfReturns']:
                            if hasattr(las, dim.lower()): self.mesh.point_data[dim] = getattr(las, dim.lower())
                else:
                    raise e1

            # Populate Fields
            self.scalar_selector.blockSignals(True)
            self.scalar_selector.clear()
            available_scalars = list(self.mesh.point_data.keys())
            
            if not available_scalars: self.scalar_selector.addItem("None")
            else: self.scalar_selector.addItems(available_scalars)
            
            # Default Field
            default_field = "None"
            if 'Classification' in available_scalars: default_field = 'Classification'
            elif 'Intensity' in available_scalars: default_field = 'Intensity'
            elif 'Z' in available_scalars: default_field = 'Z'
            
            self.scalar_selector.setCurrentText(default_field)
            self.scalar_selector.blockSignals(False)

            # Initial Render (Reset Camera)
            self.render_mesh(default_field, reset_camera=True)
            
            self.plotter.add_axes()
            self.plotter.set_background("#1e1e1e")
            
            if self.edl_checkbox.isChecked():
                self.plotter.enable_eye_dome_lighting()
            
        except Exception as e:
            self.plotter.clear()
            self.plotter.add_text(f"Error loading file.\nDetails: {e}", color='red', font_size=12)

    def change_scalar_field(self, field_name):
        self.render_mesh(field_name, reset_camera=False)

    def toggle_edl(self, state):
        if self.edl_checkbox.isChecked():
            self.plotter.enable_eye_dome_lighting()
        else:
            self.plotter.disable_eye_dome_lighting()
        self.plotter.render()
    
    def change_render_mode(self, mode):
        """Change rendering mode between Points, Wireframe, and Surface."""
        self.current_render_mode = mode
        # Re-render with current scalar field
        current_field = self.scalar_selector.currentText()
        self.render_mesh(current_field, reset_camera=False)

    def render_mesh(self, field_name, reset_camera=True):
        if self.mesh is None: return
        
        # Explicitly disable EDL before modifying actors to flush the pipeline.
        was_edl = False
        try:
            if self.edl_checkbox.isChecked():
                was_edl = True
                self.plotter.disable_eye_dome_lighting()
                self.plotter.render() # Flush
        except: pass

        # Remove previous actor
        if self.actor:
            self.plotter.remove_actor(self.actor)
            
        # Styling
        scalars = None
        show_scalar_bar = False
        cmap = 'viridis'
        
        if field_name != "None":
            scalars = field_name
            show_scalar_bar = True
            if field_name == 'Classification': cmap = 'tab10'
            elif field_name == 'Intensity': cmap = 'gray'
        
        sargs = dict(
            title_font_size=20,
            label_font_size=16,
            shadow=True,
            n_labels=5,
            italic=False,
            fmt="%.2f",
            font_family="arial",
            color='white'
        )

        # Determine rendering style based on mode
        render_kwargs = {
            'scalars': scalars,
            'cmap': cmap,
            'show_scalar_bar': show_scalar_bar,
            'scalar_bar_args': sargs,
            'reset_camera': reset_camera
        }
        
        if self.current_render_mode == "Points":
            render_kwargs['style'] = 'points'
            render_kwargs['point_size'] = 3
            render_kwargs['render_points_as_spheres'] = True
        elif self.current_render_mode == "Wireframe":
            render_kwargs['style'] = 'wireframe'
            render_kwargs['line_width'] = 1
            render_kwargs['color'] = 'white' if scalars is None else None
        elif self.current_render_mode == "Surface":
            render_kwargs['style'] = 'surface'
            render_kwargs['smooth_shading'] = True
        
        # Add Mesh
        self.actor = self.plotter.add_mesh(self.mesh, **render_kwargs)
        
        # Restore EDL if needed
        if was_edl:
            self.plotter.enable_eye_dome_lighting()
            self.plotter.render()

    def toggle_fullscreen(self):
        """Toggle fullscreen mode."""
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def closeEvent(self, event):
        if hasattr(self, 'plotter'):
            try:
                # Force release of OpenGL resources
                self.plotter.disable_eye_dome_lighting()
                if hasattr(self.plotter, 'renderer'):
                    self.plotter.renderer.RemoveAllViewProps()
                    self.plotter.renderer.SetPass(None)
                self.plotter.clear()
                self.plotter.close()
            except Exception as e:
                print(f"Error closing plotter: {e}")
        event.accept()

# --- CARDS ---
class TemplateCard(QFrame):
    clicked = Signal(dict)
    edit_requested = Signal(dict)
    rename_requested = Signal(dict)
    delete_requested = Signal(dict)

    def __init__(self, template_data, is_user_template=False):
        super().__init__()
        self.template_data = template_data
        self.is_user_template = is_user_template
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.setObjectName("TemplateCard")

        # Sleek dark card design
        self.setStyleSheet("""
            #TemplateCard { 
                background-color: #2d2d2d; 
                border: 1px solid #3d3d3d; 
                border-radius: 6px; 
            }
            #TemplateCard:hover { 
                background-color: #383838; 
                border: 1px solid #5d5d5d; 
            }
            QLabel { border: none; background: transparent; }
            QPushButton {
                background: #3d3d3d;
                border: 1px solid #4d4d4d;
                border-radius: 3px;
                padding: 4px 8px;
                color: #ccc;
                font-size: 10px;
            }
            QPushButton:hover {
                background: #4d4d4d;
                border: 1px solid #5d5d5d;
            }
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(6)

        # Title with clickable area
        title_container = QWidget()
        title_container.setCursor(QCursor(Qt.PointingHandCursor))
        title_layout = QVBoxLayout()
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(2)

        title = QLabel(template_data['name'])
        title.setStyleSheet("font-weight: bold; font-size: 13px; color: #ffffff;")
        title_layout.addWidget(title)

        desc = QLabel(template_data.get('description', ''))
        desc.setStyleSheet("color: #aaaaaa; font-size: 11px;")
        desc.setWordWrap(True)
        title_layout.addWidget(desc)

        title_container.setLayout(title_layout)
        title_container.mousePressEvent = lambda e: self.clicked.emit(self.template_data)
        layout.addWidget(title_container)

        # Action buttons (only for user templates)
        if is_user_template:
            buttons_layout = QHBoxLayout()
            buttons_layout.setSpacing(4)

            try:
                import qtawesome as qta
                edit_btn = QPushButton()
                edit_btn.setIcon(qta.icon('fa5s.edit', color='#ccc'))
                edit_btn.setToolTip("Edit description")
                edit_btn.setFixedSize(28, 24)
                edit_btn.clicked.connect(lambda: self.edit_requested.emit(self.template_data))
                buttons_layout.addWidget(edit_btn)

                rename_btn = QPushButton()
                rename_btn.setIcon(qta.icon('fa5s.i-cursor', color='#ccc'))
                rename_btn.setToolTip("Rename template")
                rename_btn.setFixedSize(28, 24)
                rename_btn.clicked.connect(lambda: self.rename_requested.emit(self.template_data))
                buttons_layout.addWidget(rename_btn)

                delete_btn = QPushButton()
                delete_btn.setIcon(qta.icon('fa5s.trash', color='#f44336'))
                delete_btn.setToolTip("Delete template")
                delete_btn.setFixedSize(28, 24)
                delete_btn.clicked.connect(lambda: self.delete_requested.emit(self.template_data))
                buttons_layout.addWidget(delete_btn)
            except ImportError:
                # Fallback without icons
                edit_btn = QPushButton("Edit")
                edit_btn.clicked.connect(lambda: self.edit_requested.emit(self.template_data))
                buttons_layout.addWidget(edit_btn)

                rename_btn = QPushButton("Rename")
                rename_btn.clicked.connect(lambda: self.rename_requested.emit(self.template_data))
                buttons_layout.addWidget(rename_btn)

                delete_btn = QPushButton("Delete")
                delete_btn.clicked.connect(lambda: self.delete_requested.emit(self.template_data))
                buttons_layout.addWidget(delete_btn)

            buttons_layout.addStretch()
            layout.addLayout(buttons_layout)

        self.setLayout(layout)

class StageCard(QFrame):
    def __init__(self, node_identifier, config):
        super().__init__()
        self.node_identifier = node_identifier 
        self.config = config
        self.drag_start_pos = None
        
        self.setCursor(QCursor(Qt.OpenHandCursor))
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        
        rgb = config.get('color', (100, 100, 100))
        color_str = f"rgb({rgb[0]}, {rgb[1]}, {rgb[2]})"
        color_light = f"rgba({rgb[0]}, {rgb[1]}, {rgb[2]}, 0.15)"
        
        # Get cost indicator
        cost = config.get('cost', 'low')
        cost_icon = "●" if cost == 'low' else "●●" if cost == 'medium' else "●●●"
        
        self.setObjectName("StageCard")
        self.setStyleSheet(f"""
            #StageCard {{ 
                background: #1e1e1e;
                border: 1px solid #333; 
                border-left: 3px solid {color_str}; 
                border-radius: 6px; 
                margin: 2px 0px;
            }}
            #StageCard:hover {{ 
                background: #282828;
                border: 1px solid #444; 
                border-left: 3px solid {color_str}; 
            }}
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(4)
        
        # Top row: label + category badge
        top_row = QHBoxLayout()
        top_row.setSpacing(8)
        
        label = QLabel(config['label'])
        label.setStyleSheet("font-weight: 600; font-size: 12px; color: #f0f0f0; background: transparent;")
        top_row.addWidget(label)
        top_row.addStretch()
        
        # Cost indicator
        cost_lbl = QLabel(cost_icon)
        cost_lbl.setStyleSheet(f"font-size: 10px; color: #666; background: transparent;")
        cost_lbl.setToolTip(f"Processing cost: {cost}")
        top_row.addWidget(cost_lbl)
        
        # Category Badge
        cat_lbl = QLabel(config['category'][0].upper())  # Just first letter
        cat_lbl.setFixedSize(18, 18)
        cat_lbl.setAlignment(Qt.AlignCenter)
        cat_lbl.setStyleSheet(f"""
            font-size: 10px; 
            font-weight: bold; 
            color: #aaa; 
            background: transparent; 
            border: 1px solid #555;
            border-radius: 9px;
        """)
        cat_lbl.setToolTip(config['category'])
        top_row.addWidget(cat_lbl)
        
        layout.addLayout(top_row)
        
        # Description
        desc = QLabel(config.get('description', ''))
        desc.setStyleSheet("color: #777; font-size: 10px; background: transparent;")
        desc.setWordWrap(True)
        layout.addWidget(desc)
        
        self.setLayout(layout)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_start_pos = event.pos()
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        self.drag_start_pos = None
        super().mouseReleaseEvent(event)

    def mouseMoveEvent(self, event):
        if not (event.buttons() & Qt.LeftButton):
            return
        if not self.drag_start_pos:
            return
        
        # Check if the drag distance is sufficient
        if (event.pos() - self.drag_start_pos).manhattanLength() < QApplication.startDragDistance():
            return
        
        # Important: Accept the event to prevent parent QScrollArea from intercepting it
        event.accept()
        self.start_drag()

    def start_drag(self):
        drag = QDrag(self)
        mime_data = QMimeData()
        
        # Robust MIME data setting for NodeGraphQt
        mime_data.setText(self.node_identifier)
        id_bytes = self.node_identifier.encode('utf-8')
        mime_data.setData('application/x-node-graph-qt/node-factory', QByteArray(id_bytes))
        
        drag.setMimeData(mime_data)
        
        pixmap = QPixmap(self.size())
        self.render(pixmap)
        drag.setPixmap(pixmap)
        drag.setHotSpot(self.rect().center())
        
        drag.exec(Qt.CopyAction | Qt.MoveAction)

class PropertiesPanel(QWidget):
    property_changed = Signal(object, str, object)
    inspect_requested = Signal(str)
    preview_requested = Signal(str)

    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout()
        self.layout.setContentsMargins(10, 10, 10, 10)
        self.form_layout = QFormLayout()
        self.form_layout.setSpacing(12)
        self.layout.addLayout(self.form_layout)
        self.layout.addStretch() 
        self.setLayout(self.layout)
        self.current_node = None
        
        # Unified Stylesheet for Input widgets with better contrast
        self.setStyleSheet("""
            PropertiesPanel {
                background-color: #2d2d2d;
            }
            QLabel { 
                font-weight: bold; 
                color: #e0e0e0; 
                font-size: 11px;
                background-color: transparent;
            }
            QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox { 
                background-color: #1e1e1e; 
                color: #ffffff; 
                border: 1px solid #4d4d4d; 
                border-radius: 4px; 
                padding: 6px; 
                font-size: 11px;
            }
            QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
                border: 1px solid #4a90e2;
                background-color: #252525;
            }
            QComboBox::drop-down {
                border: none;
                background-color: #3d3d3d;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 5px solid #ccc;
                margin-right: 5px;
            }
            QComboBox QAbstractItemView {
                background-color: #2d2d2d;
                color: #ffffff;
                selection-background-color: #4a90e2;
                border: 1px solid #4d4d4d;
            }
            QPushButton { 
                background-color: #3d3d3d; 
                color: #ffffff; 
                border: 1px solid #4d4d4d;
                border-radius: 4px; 
                padding: 6px 12px;
                font-weight: bold;
            }
            QPushButton:hover { 
                background-color: #4d4d4d;
                border: 1px solid #5d5d5d;
            }
            QToolTip { 
                background-color: #2d2d2d; 
                color: #e0e0e0; 
                border: 1px solid #4a4a4a; 
                padding: 8px 12px; 
                border-radius: 6px;
                font-size: 11px;
            }
        """)

    def load_node(self, node):
        self.clear_layout()
        self.current_node = node
        if not node:
            lbl = QLabel("No node selected")
            lbl.setAlignment(Qt.AlignCenter)
            lbl.setStyleSheet("color: #666; font-style: italic; font-size: 12px; margin-top: 20px;")
            self.form_layout.addRow(lbl)
            return

        pdal_type = node.get_property('pdal_type')
        config = STAGE_DEFS.get(pdal_type)
        if not config:
            self.form_layout.addRow(QLabel(f"Unknown Type: {pdal_type}"))
            return

        # Header Section
        header_container = QWidget()
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0,0,0,10)
        
        header = QLabel(f"{config['label']}")
        header.setStyleSheet(f"color: rgb{config.get('color', (200,200,200))}; font-size: 16px; font-weight: 800;")
        header_layout.addWidget(header)
        header_layout.addStretch()
        
        # Action Buttons
        if config['category'] == 'Readers' and node.has_property('filename'):
            inspect_btn = QPushButton("Info")
            inspect_btn.setToolTip("Inspect Metadata")
            inspect_btn.clicked.connect(lambda: self.inspect_requested.emit(node.get_property('filename')))
            header_layout.addWidget(inspect_btn)
            
            preview_btn = QPushButton("View")
            preview_btn.setToolTip("3D Preview")
            preview_btn.setStyleSheet("background-color: #2563eb;")
            preview_btn.clicked.connect(lambda: self.preview_requested.emit(node.get_property('filename')))
            header_layout.addWidget(preview_btn)
            
        elif config['category'] == 'Writers' and node.has_property('filename'):
             preview_btn = QPushButton("Result")
             preview_btn.setStyleSheet("background-color: #10b981;")
             preview_btn.clicked.connect(lambda: self.preview_requested.emit(node.get_property('filename')))
             header_layout.addWidget(preview_btn)

        header_container.setLayout(header_layout)
        self.form_layout.addRow(header_container)
        
        desc = QLabel(config.get('description', ''))
        desc.setStyleSheet("font-weight: normal; color: #888; font-size: 11px; margin-bottom: 15px;")
        desc.setWordWrap(True)
        self.form_layout.addRow(desc)

        tag_edit = QLineEdit(node.get_widget('tag').get_value() if node.get_widget('tag') else node.name())
        tag_edit.textChanged.connect(lambda val: self.update_tag(val))
        self.form_layout.addRow("Tag Name:", tag_edit)
        
        # Divider
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("background-color: #333; margin: 10px 0;")
        self.form_layout.addRow(line)

        for param in config.get('params', []):
            param_name = param['name']
            current_val = node.get_property(param_name)
            widget = None
            
            # Feature 5: Documentation Tooltips
            doc_url = f"https://pdal.io/stages/{pdal_type}.html"
            help_text = param.get('help', 'No description available.')
            tooltip_text = f"<b>{param['label']}</b> <i>({param['type']})</i><br>{help_text}"
            
            label_widget = QLabel(param['label'])
            label_widget.setToolTip(tooltip_text)

            if param['type'] == 'str' or param['type'] == 'text':
                widget = QLineEdit(str(current_val))
                widget.textChanged.connect(lambda val, n=param_name: self.update_prop(n, val))
            elif param['type'] == 'int':
                widget = QSpinBox()
                widget.setRange(-999999, 999999)
                widget.setValue(int(current_val))
                widget.valueChanged.connect(lambda val, n=param_name: self.update_prop(n, val))
            elif param['type'] == 'float':
                widget = QDoubleSpinBox()
                widget.setRange(-999999.0, 999999.0)
                widget.setSingleStep(0.1)
                widget.setValue(float(current_val))
                widget.valueChanged.connect(lambda val, n=param_name: self.update_prop(n, val))
            elif param['type'] == 'bool':
                widget = QCheckBox()
                widget.setChecked(bool(current_val))
                widget.stateChanged.connect(lambda val, n=param_name: self.update_prop(n, bool(val)))
            elif param['type'] == 'select':
                widget = QComboBox()
                widget.addItems(param.get('items', []))
                widget.setCurrentText(str(current_val))
                widget.currentTextChanged.connect(lambda val, n=param_name: self.update_prop(n, val))
            elif param['type'] == 'file':
                container = QWidget()
                h_lay = QHBoxLayout()
                h_lay.setContentsMargins(0,0,0,0)
                h_lay.setSpacing(2)
                le = QLineEdit(str(current_val))
                btn = QPushButton("...")
                btn.setFixedWidth(30)
                le.textChanged.connect(lambda val, n=param_name: self.update_prop(n, val))
                btn.clicked.connect(lambda checked=False, l=le, f=param.get('filter', 'All Files (*.*)'): self.browse_file(l, f))
                h_lay.addWidget(le)
                h_lay.addWidget(btn)
                container.setLayout(h_lay)
                widget = container
            
            if widget: 
                widget.setToolTip(tooltip_text)
                self.form_layout.addRow(label_widget, widget)

    def update_tag(self, value):
        if self.current_node:
            self.current_node.set_name(value)
            if self.current_node.get_widget('tag'): self.current_node.get_widget('tag').set_value(value)
            self.property_changed.emit(self.current_node, 'tag', value)

    def update_prop(self, name, value):
        if self.current_node:
            self.current_node.set_property(name, value)
            self.property_changed.emit(self.current_node, name, value)

    def browse_file(self, line_edit, file_filter):
        fname, _ = QFileDialog.getOpenFileName(self, "Select File", "", file_filter)
        if fname: line_edit.setText(fname)

    def clear_layout(self):
        while self.form_layout.count():
            item = self.form_layout.takeAt(0)
            widget = item.widget()
            if widget: widget.deleteLater()