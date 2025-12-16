"""
PDAL Pipeline Designer - Quick Format Converter

Provides a user-friendly dialog for converting between point cloud formats.
Supports LAS, LAZ, COPC, E57, PLY, CSV, TXT, PCD, BPF and more.

Author: PDAL Pipeline Designer Team
License: MIT
"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QLineEdit, QFileDialog, QTextEdit, QFrame,
    QCheckBox, QWidget, QApplication, QMessageBox, QGroupBox
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont

try:
    import qtawesome as qta
    HAS_QTAWESOME = True
except ImportError:
    HAS_QTAWESOME = False

import os
import subprocess
import tempfile
import json


class ConversionWorker(QThread):
    """Worker thread for running PDAL conversion without freezing UI"""
    progress = Signal(int, str)
    finished = Signal(bool, str, str)
    
    def __init__(self, input_file, output_file, options=None):
        super().__init__()
        self.input_file = input_file
        self.output_file = output_file
        self.options = options or {}
        self.process = None
        
    def run(self):
        try:
            self.progress.emit(0, "Starting conversion...")
            
            # Build pdal translate command
            cmd = ['pdal', 'translate', self.input_file, self.output_file]
            
            # Add writer options
            for key, value in self.options.items():
                cmd.extend([f'--writers.{key}', str(value)])
            
            self.progress.emit(25, f"Command: {' '.join(cmd)}")
            
            # Hide console window on Windows
            startupinfo = None
            if os.name == 'nt':
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding='utf-8',
                errors='replace',
                startupinfo=startupinfo
            )
            
            self.progress.emit(50, "Converting...")
            
            stdout, stderr = self.process.communicate()
            
            if self.process.returncode == 0:
                self.progress.emit(100, "Conversion completed!")
                self.finished.emit(True, self.output_file, stdout)
            else:
                self.finished.emit(False, "", stderr)
                
        except Exception as e:
            self.finished.emit(False, "", str(e))
    
    def stop(self):
        if self.process:
            self.process.kill()


class QuickConverterDialog(QDialog):
    """Quick converter dialog for format conversion"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Quick Format Converter")
        self.setModal(True)
        self.setWindowFlags(Qt.Dialog | Qt.WindowCloseButtonHint | Qt.WindowTitleHint)
        self.setFixedSize(750, 650)
        self.conversion_worker = None
        
        # Set window icon
        import os
        icon_path = os.path.join(os.path.dirname(__file__), 'logo.ico')
        if os.path.exists(icon_path):
            from PySide6.QtGui import QIcon
            self.setWindowIcon(QIcon(icon_path))
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the converter UI"""
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # === HEADER SECTION ===
        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background: #2a2a2a;
                border-bottom: 1px solid #3a3a3a;
            }
        """)
        header_layout = QVBoxLayout()
        header_layout.setContentsMargins(20, 15, 20, 15)
        header_layout.setSpacing(3)
        
        title_text = "Quick Format Converter"
        title = QLabel(title_text)
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #4da6ff; background: transparent;")
        header_layout.addWidget(title)
        
        subtitle = QLabel("Convert point cloud files between formats with ease")
        subtitle.setStyleSheet("font-size: 12px; color: #aaa; background: transparent;")
        header_layout.addWidget(subtitle)
        
        header.setLayout(header_layout)
        main_layout.addWidget(header)
        
        # === CONTENT AREA ===
        content = QWidget()
        content.setStyleSheet("QWidget { background: #1e1e1e; }")
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(15, 12, 15, 12)
        content_layout.setSpacing(10)
        
        # Input Section
        input_group = self.create_section_group("Input File", [
            self.create_file_selector("input")
        ])
        content_layout.addWidget(input_group)
        
        # Output Section
        output_widgets = [
            self.create_format_selector(),
            self.create_file_selector("output")
        ]
        output_group = self.create_section_group("Output Configuration", output_widgets)
        content_layout.addWidget(output_group)
        
        # Advanced Options
        self.advanced_toggle = QPushButton("▶ Advanced Options")
        self.advanced_toggle.setCheckable(True)
        self.advanced_toggle.setStyleSheet("""
            QPushButton {
                text-align: left;
                padding: 10px 15px;
                background: #2a2a2a;
                border: 1px solid #3a3a3a;
                border-radius: 6px;
                color: #4da6ff;
                font-weight: 600;
                font-size: 12px;
            }
            QPushButton:hover {
                background: #333;
                border-color: #4da6ff;
            }
            QPushButton:checked {
                background: #2d2d2d;
            }
        """)
        self.advanced_toggle.clicked.connect(self.toggle_advanced_options)
        content_layout.addWidget(self.advanced_toggle)
        
        # Advanced options container
        self.advanced_widget = QWidget()
        self.advanced_widget.setVisible(False)
        self.advanced_widget.setStyleSheet("QWidget { background: #252525; border: 1px solid #3a3a3a; border-radius: 6px; padding: 10px; }")
        advanced_layout = QVBoxLayout()
        advanced_layout.setContentsMargins(15, 10, 15, 10)
        advanced_layout.setSpacing(10)
        
        # Compression (for LAS/LAZ)
        self.compression_layout = QHBoxLayout()
        self.compression_label = QLabel("Compression:")
        self.compression_label.setStyleSheet("color: #ccc; font-weight: 600;")
        self.compression_layout.addWidget(self.compression_label)
        self.compression_combo = QComboBox()
        self.compression_combo.addItems(['lazperf', 'laszip', 'none'])
        self.compression_combo.setStyleSheet("""
            QComboBox { 
                padding: 5px; 
                background: #1e1e1e; 
                color: #ffffff; 
                border: 1px solid #4d4d4d; 
                border-radius: 4px;
            }
            QComboBox::drop-down {
                border: none;
                background: #3d3d3d;
            }
            QComboBox QAbstractItemView {
                background-color: #2d2d2d;
                color: #ffffff;
                selection-background-color: #4a90e2;
                border: 1px solid #4d4d4d;
            }
        """)
        self.compression_layout.addWidget(self.compression_combo)
        self.compression_layout.addStretch()
        advanced_layout.addLayout(self.compression_layout)
        
        # Storage mode (for PLY)
        self.storage_layout = QHBoxLayout()
        self.storage_label = QLabel("Storage Mode:")
        self.storage_label.setStyleSheet("color: #ccc; font-weight: 600;")
        self.storage_layout.addWidget(self.storage_label)
        self.storage_combo = QComboBox()
        self.storage_combo.addItems(['little endian', 'big endian', 'ascii'])
        self.storage_combo.setStyleSheet("""
            QComboBox { 
                padding: 5px; 
                background: #1e1e1e; 
                color: #ffffff; 
                border: 1px solid #4d4d4d; 
                border-radius: 4px;
            }
            QComboBox::drop-down {
                border: none;
                background: #3d3d3d;
            }
            QComboBox QAbstractItemView {
                background-color: #2d2d2d;
                color: #ffffff;
                selection-background-color: #4a90e2;
                border: 1px solid #4d4d4d;
            }
        """)
        self.storage_layout.addWidget(self.storage_combo)
        self.storage_layout.addStretch()
        advanced_layout.addLayout(self.storage_layout)
        
        # Field order (for CSV/TXT)
        self.field_layout = QHBoxLayout()
        self.field_label = QLabel("Field Order:")
        self.field_label.setStyleSheet("color: #ccc; font-weight: 600;")
        self.field_layout.addWidget(self.field_label)
        self.field_edit = QLineEdit("X,Y,Z,Intensity")
        self.field_edit.setStyleSheet("QLineEdit { padding: 5px; background: #1e1e1e; color: #ffffff; border: 1px solid #4d4d4d; border-radius: 4px; }")
        self.field_layout.addWidget(self.field_edit)
        advanced_layout.addLayout(self.field_layout)
        
        # Separator (for CSV/TXT)
        self.separator_layout = QHBoxLayout()
        self.separator_label = QLabel("Separator:")
        self.separator_label.setStyleSheet("color: #ccc; font-weight: 600;")
        self.separator_layout.addWidget(self.separator_label)
        self.separator_edit = QLineEdit(",")
        self.separator_edit.setFixedWidth(80)
        self.separator_edit.setStyleSheet("QLineEdit { padding: 5px; background: #1e1e1e; color: #ffffff; border: 1px solid #4d4d4d; border-radius: 4px; }")
        self.separator_layout.addWidget(self.separator_edit)
        self.separator_layout.addStretch()
        advanced_layout.addLayout(self.separator_layout)
        
        self.advanced_widget.setLayout(advanced_layout)
        content_layout.addWidget(self.advanced_widget)
        
        self.update_options_visibility()
        
        # Console output (combined progress and log)
        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setMaximumHeight(100)
        self.log_output.setStyleSheet("""
            QTextEdit {
                background: #2a2a2a;
                color: #ddd;
                border: 1px solid #3a3a3a;
                border-radius: 4px;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 10px;
                padding: 8px;
            }
        """)
        content_layout.addWidget(self.log_output)
        
        content.setLayout(content_layout)
        main_layout.addWidget(content)
        
        # === FOOTER - Buttons ===
        footer = QFrame()
        footer.setStyleSheet("QFrame { background: #232323; border-top: 1px solid #3a3a3a; }")
        footer_layout = QHBoxLayout()
        footer_layout.setContentsMargins(15, 12, 15, 12)
        footer_layout.addStretch()
        
        # Convert Button
        self.btn_convert = QPushButton()
        if HAS_QTAWESOME:
            self.btn_convert.setIcon(qta.icon('fa5s.exchange-alt', color='white'))
        self.btn_convert.setText("Convert")
        self.btn_convert.setStyleSheet("""
            QPushButton {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2563eb,
                    stop:1 #1e40af
                );
                color: white;
                border: none;
                border-radius: 6px;
                padding: 12px 24px;
                font-weight: 600;
                font-size: 13px;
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
        self.btn_convert.clicked.connect(self.convert)
        footer_layout.addWidget(self.btn_convert)
        
        # Close Button
        self.btn_close = QPushButton()
        if HAS_QTAWESOME:
            self.btn_close.setIcon(qta.icon('fa5s.times', color='#ccc'))
        self.btn_close.setText("Close")
        self.btn_close.setStyleSheet("""
            QPushButton {
                background: #2a2a2a;
                color: #ccc;
                border: 1px solid #3a3a3a;
                border-radius: 6px;
                padding: 12px 24px;
                font-weight: 600;
                font-size: 13px;
            }
            QPushButton:hover {
                background: #333;
                border-color: #4a4a4a;
            }
        """)
        self.btn_close.clicked.connect(self.reject)
        footer_layout.addWidget(self.btn_close)
        
        footer.setLayout(footer_layout)
        main_layout.addWidget(footer)
        
        self.setLayout(main_layout)
    
    def create_section_group(self, title, widgets):
        """Create a styled section group"""
        group = QGroupBox(title)
        group.setStyleSheet("""
            QGroupBox {
                font-weight: 600;
                font-size: 13px;
                border: 2px solid #3a3a3a;
                border-radius: 8px;
                margin-top: 14px;
                padding-top: 18px;
                background: #252525;
            }
            QGroupBox::title {
                color: #4da6ff;
                subcontrol-origin: margin;
                left: 18px;
                padding: 0 10px;
            }
        """)
        layout = QVBoxLayout()
        layout.setContentsMargins(12, 8, 12, 10)
        layout.setSpacing(8)
        for widget in widgets:
            if isinstance(widget, QHBoxLayout):
                layout.addLayout(widget)
            else:
                layout.addWidget(widget)
        group.setLayout(layout)
        return group
    
    def create_file_selector(self, file_type):
        """Create file selector widget"""
        layout = QHBoxLayout()
        layout.setSpacing(10)
        
        label = QLabel(f"{file_type.capitalize()} File:")
        label.setStyleSheet("color: #ccc; font-weight: 600; min-width: 80px;")
        layout.addWidget(label)
        
        if file_type == "input":
            self.input_file_edit = QLineEdit()
            self.input_file_edit.setPlaceholderText("Select input file...")
            self.input_file_edit.setStyleSheet("QLineEdit { padding: 8px; background: #1e1e1e; color: #ffffff; border: 1px solid #4d4d4d; border-radius: 4px; }")
            layout.addWidget(self.input_file_edit)
            
            btn = QPushButton("Browse")
            btn.setFixedWidth(90)
            btn.clicked.connect(self.browse_input)
        else:
            self.output_file_edit = QLineEdit()
            self.output_file_edit.setPlaceholderText("Select output file...")
            self.output_file_edit.setStyleSheet("QLineEdit { padding: 8px; background: #1e1e1e; color: #ffffff; border: 1px solid #4d4d4d; border-radius: 4px; }")
            layout.addWidget(self.output_file_edit)
            
            btn = QPushButton("Browse")
            btn.setFixedWidth(90)
            btn.clicked.connect(self.browse_output)
        
        btn.setStyleSheet("""
            QPushButton {
                background: #3a3a3a;
                color: #ddd;
                border: 1px solid #4a4a4a;
                border-radius: 4px;
                padding: 8px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #4a4a4a;
            }
        """)
        layout.addWidget(btn)
        
        return layout
    
    def create_format_selector(self):
        """Create format selector widget"""
        layout = QHBoxLayout()
        layout.setSpacing(10)
        
        label = QLabel("Output Format:")
        label.setStyleSheet("color: #ccc; font-weight: 600; min-width: 80px;")
        layout.addWidget(label)
        
        self.format_combo = QComboBox()
        self.format_combo.addItems(['LAS', 'LAZ', 'COPC.LAZ', 'E57', 'PLY', 'CSV', 'TXT', 'PCD', 'BPF'])
        self.format_combo.setCurrentText('LAZ')
        self.format_combo.currentTextChanged.connect(self.on_format_changed)
        self.format_combo.setStyleSheet("""
            QComboBox {
                padding: 8px;
                background: #1e1e1e;
                color: #ffffff;
                border: 1px solid #4d4d4d;
                border-radius: 4px;
                min-width: 150px;
            }
            QComboBox:hover {
                border-color: #4da6ff;
            }
            QComboBox::drop-down {
                border: none;
                background: #3d3d3d;
            }
            QComboBox QAbstractItemView {
                background-color: #2d2d2d;
                color: #ffffff;
                selection-background-color: #4a90e2;
                border: 1px solid #4d4d4d;
            }
        """)
        layout.addWidget(self.format_combo)
        layout.addStretch()
        
        return layout
    
    def browse_input(self):
        """Browse for input file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Input File",
            "",
            "All Supported (*.las *.laz *.copc.laz *.e57 *.ply *.txt *.csv *.xyz *.pts *.pcd *.bpf);;All Files (*.*)"
        )
        if file_path:
            self.input_file_edit.setText(file_path)
            
            if not self.output_file_edit.text():
                base_name = os.path.splitext(file_path)[0]
                ext = self.format_combo.currentText().lower()
                self.output_file_edit.setText(f"{base_name}_converted.{ext}")
    
    def browse_output(self):
        """Browse for output file"""
        ext = self.format_combo.currentText().lower()
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Select Output File",
            "",
            f"{ext.upper()} Files (*.{ext});;All Files (*.*)"
        )
        if file_path:
            self.output_file_edit.setText(file_path)
    
    def toggle_advanced_options(self):
        """Toggle advanced options visibility"""
        is_visible = self.advanced_widget.isVisible()
        self.advanced_widget.setVisible(not is_visible)
        
        if is_visible:
            self.advanced_toggle.setText("▶ Advanced Options")
        else:
            self.advanced_toggle.setText("▼ Advanced Options")
    
    def update_options_visibility(self):
        """Show/hide options based on selected format"""
        format_text = self.format_combo.currentText().upper()
        
        self.compression_label.setVisible(False)
        self.compression_combo.setVisible(False)
        self.storage_label.setVisible(False)
        self.storage_combo.setVisible(False)
        self.field_label.setVisible(False)
        self.field_edit.setVisible(False)
        self.separator_label.setVisible(False)
        self.separator_edit.setVisible(False)
        
        if format_text in ['LAS', 'LAZ', 'COPC.LAZ']:
            self.compression_label.setVisible(True)
            self.compression_combo.setVisible(True)
        elif format_text == 'PLY':
            self.storage_label.setVisible(True)
            self.storage_combo.setVisible(True)
        elif format_text in ['CSV', 'TXT']:
            self.field_label.setVisible(True)
            self.field_edit.setVisible(True)
            self.separator_label.setVisible(True)
            self.separator_edit.setVisible(True)
    
    def on_format_changed(self, format_text):
        """Update output file extension when format changes"""
        if self.output_file_edit.text():
            base = os.path.splitext(self.output_file_edit.text())[0]
            ext = format_text.lower()
            self.output_file_edit.setText(f"{base}.{ext}")
        
        self.update_options_visibility()
    
    def convert(self):
        """Execute the conversion using pdal translate"""
        input_file = self.input_file_edit.text()
        output_file = self.output_file_edit.text()
        
        if not input_file or not output_file:
            QMessageBox.warning(self, "Missing Files", "Please select both input and output files.")
            return
        
        if not os.path.exists(input_file):
            QMessageBox.warning(self, "File Not Found", f"Input file not found:\n{input_file}")
            return
        
        self.log_output.clear()
        self.log_output.append(f"Converting: {os.path.basename(input_file)}")
        self.log_output.append(f"To: {os.path.basename(output_file)}")
        self.log_output.append("")
        
        # Build writer options based on format
        options = self.build_writer_options()
        
        try:
            self.log_output.append("Using pdal translate for conversion...")
            self.btn_convert.setEnabled(False)
            
            self.conversion_worker = ConversionWorker(input_file, output_file, options)
            self.conversion_worker.progress.connect(self.on_progress)
            self.conversion_worker.finished.connect(self.on_finished)
            self.conversion_worker.start()
                
        except Exception as e:
            self.log_output.append(f"[ERROR] {str(e)}")
            QMessageBox.critical(self, "Error", f"An error occurred:\n\n{str(e)}")
            self.btn_convert.setEnabled(True)
    
    def on_progress(self, percent, message):
        """Handle progress updates from worker"""
        self.log_output.append(f"[{percent}%] {message}")
        QApplication.processEvents()
    
    def on_finished(self, success, output_file, message):
        """Handle conversion completion"""
        self.btn_convert.setEnabled(True)
        
        if success:
            self.log_output.append("[SUCCESS] Conversion completed successfully!")
            self.log_output.append(f"Output: {output_file}")
            QMessageBox.information(self, "Success", f"File converted successfully!\n\nOutput: {output_file}")
        else:
            self.log_output.append("[ERROR] Conversion failed!")
            self.log_output.append(message)
            QMessageBox.critical(self, "Error", f"Conversion failed:\n\n{message}")
    
    def build_writer_options(self):
        """Build writer options for pdal translate"""
        options = {}
        
        format_text = self.format_combo.currentText().upper()
        
        # Get the appropriate writer type based on output extension
        output_file = self.output_file_edit.text()
        if output_file:
            output_ext = os.path.splitext(output_file)[1].lower()
            
            # Map extension to writer type for options
            if output_ext in ['.las', '.laz']:
                writer_prefix = 'las'
                if format_text in ['LAS', 'LAZ', 'COPC.LAZ']:
                    options[f'{writer_prefix}.compression'] = self.compression_combo.currentText()
            elif output_ext == '.ply':
                writer_prefix = 'ply'
                options[f'{writer_prefix}.storage_mode'] = self.storage_combo.currentText()
            elif output_ext in ['.txt', '.csv']:
                writer_prefix = 'text'
                options[f'{writer_prefix}.order'] = self.field_edit.text()
                options[f'{writer_prefix}.delimiter'] = self.separator_edit.text()
        
        return options
    
    def closeEvent(self, event):
        """Clean up on close"""
        if self.conversion_worker and self.conversion_worker.isRunning():
            self.conversion_worker.stop()
            self.conversion_worker.wait()
        event.accept()
