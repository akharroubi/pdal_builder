"""
PDAL Pipeline Designer - Enhanced Widgets

Advanced UI components for the pipeline editor:
- JsonSyntaxHighlighter: Syntax highlighting for JSON
- EditableJsonEditor: Editable JSON editor with validation
- PipelineTableViewer: Tabular view of pipeline stages
- EnhancedPropertiesPanel: Advanced property editor with grouping

Author: PDAL Pipeline Designer Team
License: MIT
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QLineEdit,
    QSpinBox, QDoubleSpinBox, QCheckBox, QComboBox, QPushButton, QFrame,
    QTextEdit, QTableWidget, QTableWidgetItem, QHeaderView, QScrollArea,
    QSplitter, QGroupBox, QFileDialog
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QFont, QSyntaxHighlighter, QTextCharFormat, QColor
import json
import re

from config import STAGE_DEFS
from parameter_config import is_basic_param, is_advanced_param, get_basic_params, get_advanced_params


class JsonSyntaxHighlighter(QSyntaxHighlighter):
    """Syntax highlighter for JSON with PDAL-specific highlighting."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Define formats
        self.key_format = QTextCharFormat()
        self.key_format.setForeground(QColor("#9cdcfe"))  # Light blue
        self.key_format.setFontWeight(QFont.Bold)
        
        self.string_format = QTextCharFormat()
        self.string_format.setForeground(QColor("#ce9178"))  # Orange
        
        self.number_format = QTextCharFormat()
        self.number_format.setForeground(QColor("#b5cea8"))  # Light green
        
        self.boolean_format = QTextCharFormat()
        self.boolean_format.setForeground(QColor("#569cd6"))  # Blue
        
        self.null_format = QTextCharFormat()
        self.null_format.setForeground(QColor("#569cd6"))
        
        self.bracket_format = QTextCharFormat()
        self.bracket_format.setForeground(QColor("#ffd700"))  # Gold
        self.bracket_format.setFontWeight(QFont.Bold)
        
        self.comment_format = QTextCharFormat()
        self.comment_format.setForeground(QColor("#6a9955"))  # Green
        self.comment_format.setFontItalic(True)
    
    def highlightBlock(self, text):
        # Highlight JSON keys
        key_pattern = r'"([^"]+)"\s*:'
        for match in re.finditer(key_pattern, text):
            self.setFormat(match.start(), match.end() - match.start(), self.key_format)
        
        # Highlight strings
        string_pattern = r'"([^"]*)"'
        for match in re.finditer(string_pattern, text):
            if not re.match(key_pattern, text[match.start():match.end() + 2]):
                self.setFormat(match.start(), match.end() - match.start(), self.string_format)
        
        # Highlight numbers
        number_pattern = r'\b-?\d+\.?\d*\b'
        for match in re.finditer(number_pattern, text):
            self.setFormat(match.start(), match.end() - match.start(), self.number_format)
        
        # Highlight booleans
        boolean_pattern = r'\b(true|false)\b'
        for match in re.finditer(boolean_pattern, text):
            self.setFormat(match.start(), match.end() - match.start(), self.boolean_format)
        
        # Highlight null
        null_pattern = r'\bnull\b'
        for match in re.finditer(null_pattern, text):
            self.setFormat(match.start(), match.end() - match.start(), self.null_format)
        
        # Highlight brackets
        bracket_pattern = r'[\[\]{}]'
        for match in re.finditer(bracket_pattern, text):
            self.setFormat(match.start(), match.end() - match.start(), self.bracket_format)
        
        # Highlight comments
        comment_pattern = r'//.*'
        for match in re.finditer(comment_pattern, text):
            self.setFormat(match.start(), match.end() - match.start(), self.comment_format)


class EditableJsonEditor(QWidget):
    """Editable JSON editor with syntax highlighting and validation."""
    
    json_changed = Signal(str)  # Emits valid JSON string
    
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Toolbar
        toolbar = QHBoxLayout()
        toolbar.setContentsMargins(10, 5, 10, 5)
        
        self.status_label = QLabel("✓ Valid JSON")
        self.status_label.setStyleSheet("color: #4ade80; font-weight: bold;")
        toolbar.addWidget(self.status_label)
        
        toolbar.addStretch()
        
        format_btn = QPushButton("Format")
        format_btn.setToolTip("Auto-format JSON")
        format_btn.clicked.connect(self.format_json)
        toolbar.addWidget(format_btn)
        
        validate_btn = QPushButton("Validate")
        validate_btn.setToolTip("Validate JSON syntax")
        validate_btn.clicked.connect(self.validate_json)
        toolbar.addWidget(validate_btn)
        
        apply_btn = QPushButton("Apply Changes")
        apply_btn.setStyleSheet("background-color: #2563eb; color: white; font-weight: bold;")
        apply_btn.setToolTip("Apply changes to pipeline")
        apply_btn.clicked.connect(self.apply_changes)
        toolbar.addWidget(apply_btn)
        
        save_template_btn = QPushButton("Save as Template")
        save_template_btn.setStyleSheet("background-color: #10b981; color: white; font-weight: bold;")
        save_template_btn.setToolTip("Save current pipeline as a reusable template")
        save_template_btn.clicked.connect(self.save_as_template)
        toolbar.addWidget(save_template_btn)
        
        layout.addLayout(toolbar)
        
        # Text editor
        self.text_edit = QTextEdit()
        self.text_edit.setFont(QFont("Consolas", 10))
        self.text_edit.setStyleSheet("""
            QTextEdit { 
                background-color: #1e1e1e; 
                color: #d4d4d4; 
                border: 1px solid #3d3d3d;
                border-radius: 4px;
                padding: 10px;
            }
        """)
        self.text_edit.setTabStopDistance(20)
        
        # Syntax highlighter
        self.highlighter = JsonSyntaxHighlighter(self.text_edit.document())
        
        layout.addWidget(self.text_edit)
        self.setLayout(layout)
        
        # Track if user has made changes
        self.text_edit.textChanged.connect(self.on_text_changed)
        self.has_changes = False
    
    def on_text_changed(self):
        self.has_changes = True
        self.validate_json(silent=True)
    
    def update_json(self, json_str):
        """Update editor content without triggering change signal."""
        self.text_edit.blockSignals(True)
        self.text_edit.setText(json_str)
        self.text_edit.blockSignals(False)
        self.has_changes = False
        self.validate_json(silent=True)
    
    def get_json(self):
        """Get current JSON text."""
        return self.text_edit.toPlainText()
    
    def validate_json(self, silent=False):
        """Validate JSON syntax and update status."""
        try:
            json_text = self.text_edit.toPlainText()
            json.loads(json_text)
            self.status_label.setText("✓ Valid JSON")
            self.status_label.setStyleSheet("color: #4ade80; font-weight: bold;")
            return True
        except json.JSONDecodeError as e:
            if not silent:
                self.status_label.setText(f"✗ Error: {str(e)}")
            else:
                self.status_label.setText(f"✗ JSON Error (line {e.lineno})")
            self.status_label.setStyleSheet("color: #ef4444; font-weight: bold;")
            return False
    
    def format_json(self):
        """Auto-format JSON with proper indentation."""
        try:
            json_text = self.text_edit.toPlainText()
            parsed = json.loads(json_text)
            formatted = json.dumps(parsed, indent=2)
            self.update_json(formatted)
            self.status_label.setText("✓ Formatted")
            self.status_label.setStyleSheet("color: #4ade80; font-weight: bold;")
        except json.JSONDecodeError as e:
            self.status_label.setText(f"✗ Cannot format: {str(e)}")
            self.status_label.setStyleSheet("color: #ef4444; font-weight: bold;")
    
    def apply_changes(self):
        """Apply changes to pipeline."""
        if self.validate_json():
            self.json_changed.emit(self.get_json())
            self.has_changes = False
    
    def save_as_template(self):
        """Save current pipeline as template - delegates to main window."""
        # Find parent PdalApp window
        parent = self.parent()
        while parent and not hasattr(parent, 'save_current_pipeline_as_template'):
            parent = parent.parent()
        
        if parent and hasattr(parent, 'save_current_pipeline_as_template'):
            parent.save_current_pipeline_as_template()
        else:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "Error", "Cannot save template: Main window not found")


class PipelineTableViewer(QWidget):
    """Table view of pipeline stages with inline editing."""
    
    stage_selected = Signal(str)  # Emits node ID
    stage_modified = Signal(str, str, object)  # node_id, param_name, value
    
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Toolbar
        toolbar = QHBoxLayout()
        toolbar.setContentsMargins(10, 5, 10, 5)
        
        title = QLabel("Pipeline Stages")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #e0e0e0;")
        toolbar.addWidget(title)
        
        toolbar.addStretch()
        
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh_table)
        toolbar.addWidget(refresh_btn)
        
        layout.addLayout(toolbar)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["#", "Type", "Key Parameters", "Tag", "Status"])
        
        # Style table
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: 1px solid #3d3d3d;
                gridline-color: #3d3d3d;
            }
            QTableWidget::item {
                padding: 8px;
            }
            QTableWidget::item:selected {
                background-color: #2563eb;
            }
            QHeaderView::section {
                background-color: #2d2d2d;
                color: #e0e0e0;
                padding: 8px;
                border: 1px solid #3d3d3d;
                font-weight: bold;
            }
        """)
        
        # Configure columns
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)  # #
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)  # Type
        header.setSectionResizeMode(2, QHeaderView.Stretch)  # Key Parameters
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)  # Tag
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)  # Status
        
        self.table.itemSelectionChanged.connect(self.on_selection_changed)
        
        layout.addWidget(self.table)
        self.setLayout(layout)
        
        self.nodes = []
    
    def update_from_graph(self, graph):
        """Update table from node graph."""
        self.table.setRowCount(0)
        self.nodes = []
        
        all_nodes = graph.all_nodes()
        if not all_nodes:
            return
        
        # Sort nodes by position (left to right, top to bottom)
        sorted_nodes = sorted(all_nodes, key=lambda n: (n.pos()[0], n.pos()[1]))
        
        for idx, node in enumerate(sorted_nodes):
            self.nodes.append(node)
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            # Index
            idx_item = QTableWidgetItem(str(idx + 1))
            idx_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row, 0, idx_item)
            
            # Stage type
            pdal_type = node.get_property('pdal_type')
            config = STAGE_DEFS.get(pdal_type, {})
            label = config.get('label', pdal_type)
            
            type_item = QTableWidgetItem(label)
            color = config.get('color', (200, 200, 200))
            type_item.setForeground(QColor(*color))
            self.table.setItem(row, 1, type_item)
            
            # Key parameters
            params = []
            for param in config.get('params', [])[:3]:  # Show first 3 params
                param_name = param['name']
                value = node.get_property(param_name)
                if value and str(value) != str(param.get('default', '')):
                    params.append(f"{param['label']}: {value}")
            
            params_text = ", ".join(params) if params else "Default settings"
            params_item = QTableWidgetItem(params_text)
            params_item.setForeground(QColor(150, 150, 150))
            self.table.setItem(row, 2, params_item)
            
            # Tag
            tag = node.get_widget('tag').get_value() if node.get_widget('tag') else node.name()
            tag_item = QTableWidgetItem(tag)
            tag_item.setForeground(QColor(180, 180, 180))
            self.table.setItem(row, 3, tag_item)
            
            # Status
            status_item = QTableWidgetItem("✓")
            status_item.setTextAlignment(Qt.AlignCenter)
            status_item.setForeground(QColor(74, 222, 128))
            self.table.setItem(row, 4, status_item)
    
    def on_selection_changed(self):
        """Handle row selection."""
        selected = self.table.selectedItems()
        if selected:
            row = selected[0].row()
            if row < len(self.nodes):
                node = self.nodes[row]
                self.stage_selected.emit(node.id)
    
    def refresh_table(self):
        """Refresh table data."""
        # This will be connected to parent's update method
        pass


class EnhancedPropertiesPanel(QWidget):
    """Enhanced properties panel with basic/advanced parameter organization."""
    
    property_changed = Signal(object, str, object)
    inspect_requested = Signal(str)
    preview_requested = Signal(str)
    
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout()
        self.layout.setContentsMargins(10, 10, 10, 10)
        self.setLayout(self.layout)
        self.current_node = None
        self.show_advanced = False
        
        # Unified Stylesheet
        self.setStyleSheet("""
            QLabel { font-weight: bold; color: #cccccc; font-size: 11px; }
            QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox { 
                background-color: #252525; 
                color: white; 
                border: 1px solid #3d3d3d; 
                border-radius: 4px; 
                padding: 6px; 
                font-size: 11px;
            }
            QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
                border: 1px solid #4a90e2;
                background-color: #2a2a2a;
            }
            QPushButton { 
                background-color: #444; 
                color: white; 
                border-radius: 4px; 
                padding: 6px 12px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #555; }
            QGroupBox {
                border: 1px solid #3d3d3d;
                border-radius: 6px;
                margin-top: 12px;
                padding-top: 12px;
                font-weight: bold;
                color: #e0e0e0;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
    
    def load_node(self, node):
        """Load node properties with basic/advanced organization."""
        # Clear existing layout
        while self.layout.count():
            child = self.layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        self.current_node = node
        if not node:
            lbl = QLabel("No node selected")
            lbl.setAlignment(Qt.AlignCenter)
            lbl.setStyleSheet("color: #666; font-style: italic; font-size: 12px; margin-top: 20px;")
            self.layout.addWidget(lbl)
            return
        
        pdal_type = node.get_property('pdal_type')
        config = STAGE_DEFS.get(pdal_type)
        if not config:
            self.layout.addWidget(QLabel(f"Unknown Type: {pdal_type}"))
            return
        
        # Scroll area for parameters
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout()
        scroll_layout.setContentsMargins(0, 0, 10, 0)
        
        # Header Section
        header_container = QWidget()
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 10)
        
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
        scroll_layout.addWidget(header_container)
        
        desc = QLabel(config.get('description', ''))
        desc.setStyleSheet("font-weight: normal; color: #888; font-size: 11px; margin-bottom: 15px;")
        desc.setWordWrap(True)
        scroll_layout.addWidget(desc)
        
        # Stage Type (always visible, read-only)
        type_form = QFormLayout()
        type_form.setSpacing(12)
        type_label = QLabel(pdal_type)
        type_label.setStyleSheet("font-weight: normal; color: #aaa; font-size: 11px; font-family: monospace;")
        type_form.addRow("Stage Type:", type_label)
        scroll_layout.addLayout(type_form)
        
        # Tag name
        tag_form = QFormLayout()
        tag_form.setSpacing(12)
        tag_edit = QLineEdit(node.get_widget('tag').get_value() if node.get_widget('tag') else node.name())
        tag_edit.textChanged.connect(lambda val: self.update_tag(val))
        tag_form.addRow("Tag Name:", tag_edit)
        scroll_layout.addLayout(tag_form)
        
        # Divider
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("background-color: #333; margin: 10px 0;")
        scroll_layout.addWidget(line)
        
        # Basic Parameters Group
        basic_params = get_basic_params(pdal_type)
        if basic_params:
            basic_group = QGroupBox("Essential Parameters")
            basic_form = QFormLayout()
            basic_form.setSpacing(12)
            
            for param in config.get('params', []):
                if param['name'] in basic_params:
                    self._add_parameter_widget(param, node, pdal_type, basic_form)
            
            basic_group.setLayout(basic_form)
            scroll_layout.addWidget(basic_group)
        
        # Advanced Parameters Group (collapsible)
        advanced_params = get_advanced_params(pdal_type)
        if advanced_params:
            # Advanced toggle button
            self.advanced_toggle = QPushButton("▶ Show Advanced Parameters")
            self.advanced_toggle.setStyleSheet("""
                QPushButton {
                    background-color: #2d2d2d;
                    text-align: left;
                    padding: 10px;
                    border: 1px solid #3d3d3d;
                }
                QPushButton:hover {
                    background-color: #3d3d3d;
                }
            """)
            self.advanced_toggle.clicked.connect(self.toggle_advanced)
            scroll_layout.addWidget(self.advanced_toggle)
            
            # Advanced group (initially hidden)
            self.advanced_group = QGroupBox("Advanced Parameters")
            advanced_form = QFormLayout()
            advanced_form.setSpacing(12)
            
            for param in config.get('params', []):
                if param['name'] in advanced_params:
                    self._add_parameter_widget(param, node, pdal_type, advanced_form)
            
            self.advanced_group.setLayout(advanced_form)
            self.advanced_group.setVisible(False)
            scroll_layout.addWidget(self.advanced_group)
        
        scroll_layout.addStretch()
        scroll_widget.setLayout(scroll_layout)
        scroll.setWidget(scroll_widget)
        self.layout.addWidget(scroll)
    
    def _add_parameter_widget(self, param, node, pdal_type, form_layout):
        """Add a parameter widget to the form."""
        param_name = param['name']
        current_val = node.get_property(param_name)
        
        doc_url = f"https://pdal.io/stages/{pdal_type}.html"
        help_text = param.get('help', 'No description available.')
        tooltip_text = f"<b>{param['label']}</b> <i>({param['type']})</i><br>{help_text}"
        
        label_widget = QLabel(param['label'])
        label_widget.setToolTip(tooltip_text)
        
        widget = None
        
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
            widget.setDecimals(3)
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
            h_layout = QHBoxLayout()
            h_layout.setContentsMargins(0, 0, 0, 0)
            line_edit = QLineEdit(str(current_val))
            line_edit.textChanged.connect(lambda val, n=param_name: self.update_prop(n, val))
            browse_btn = QPushButton("Browse")
            browse_btn.clicked.connect(lambda checked, n=param_name, le=line_edit, p=param: self.browse_file(n, le, p))
            h_layout.addWidget(line_edit)
            h_layout.addWidget(browse_btn)
            container.setLayout(h_layout)
            widget = container
        
        if widget:
            widget.setToolTip(tooltip_text)
            form_layout.addRow(label_widget, widget)
    
    def toggle_advanced(self):
        """Toggle advanced parameters visibility."""
        self.show_advanced = not self.show_advanced
        if hasattr(self, 'advanced_group'):
            self.advanced_group.setVisible(self.show_advanced)
            if self.show_advanced:
                self.advanced_toggle.setText("▼ Hide Advanced Parameters")
            else:
                self.advanced_toggle.setText("▶ Show Advanced Parameters")
    
    def update_prop(self, name, value):
        """Update node property."""
        if self.current_node:
            self.current_node.set_property(name, value)
            self.property_changed.emit(self.current_node, name, value)
    
    def update_tag(self, value):
        """Update node tag."""
        if self.current_node and self.current_node.get_widget('tag'):
            self.current_node.get_widget('tag').set_value(value)
            self.current_node.set_name(value)
    
    def browse_file(self, param_name, line_edit, param):
        """Browse for file."""
        file_filter = param.get('filter', 'All Files (*.*)')
        if param.get('required'):
            filename, _ = QFileDialog.getOpenFileName(self, f"Select {param['label']}", "", file_filter)
        else:
            filename, _ = QFileDialog.getSaveFileName(self, f"Select {param['label']}", "", file_filter)
        
        if filename:
            line_edit.setText(filename)
            self.update_prop(param_name, filename)
    
    def clear_layout(self):
        """Clear the layout."""
        while self.layout.count():
            child = self.layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
