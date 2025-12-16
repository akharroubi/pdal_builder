"""
Template Management System
Allows users to create, edit, rename, and delete pipeline templates
"""
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QPushButton, QLineEdit, QTextEdit, QListWidget,
                               QListWidgetItem, QMessageBox, QInputDialog, QFrame)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
import json
import os

try:
    import qtawesome as qta
    HAS_QTAWESOME = True
except ImportError:
    HAS_QTAWESOME = False


class TemplateManagerDialog(QDialog):
    """Dialog for managing pipeline templates"""
    templates_changed = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_app = parent
        self.setWindowTitle("Template Manager")
        self.resize(900, 600)
        self.templates_file = self.get_templates_file()
        self.load_user_templates()
        self.setup_ui()
        
    def get_templates_file(self):
        """Get path to user templates file"""
        config_dir = os.path.join(os.path.expanduser("~"), ".pdal_pipeline_builder")
        os.makedirs(config_dir, exist_ok=True)
        return os.path.join(config_dir, "user_templates.json")
    
    def load_user_templates(self):
        """Load user-created templates from file"""
        if os.path.exists(self.templates_file):
            try:
                with open(self.templates_file, 'r') as f:
                    self.user_templates = json.load(f)
            except:
                self.user_templates = []
        else:
            self.user_templates = []
    
    def save_user_templates(self):
        """Save user templates to file"""
        try:
            with open(self.templates_file, 'w') as f:
                json.dump(self.user_templates, f, indent=2)
            self.templates_changed.emit()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save templates:\n{str(e)}")
    
    def setup_ui(self):
        """Setup the UI"""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Title
        title = QLabel("Template Manager")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #4da6ff;")
        layout.addWidget(title)
        
        subtitle = QLabel("Create, edit, rename, and delete your custom pipeline templates")
        subtitle.setStyleSheet("color: #888; font-size: 12px;")
        layout.addWidget(subtitle)
        
        # Main content area
        content_layout = QHBoxLayout()
        
        # Left side - Template list
        left_panel = QVBoxLayout()
        left_panel.setSpacing(10)
        
        list_label = QLabel("Your Templates")
        list_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        left_panel.addWidget(list_label)
        
        self.template_list = QListWidget()
        self.template_list.setStyleSheet("""
            QListWidget {
                background: #2b2b2b;
                border: 1px solid #404040;
                border-radius: 5px;
                padding: 5px;
            }
            QListWidget::item {
                padding: 8px;
                border-radius: 3px;
                margin: 2px;
            }
            QListWidget::item:selected {
                background: #4da6ff;
                color: white;
            }
            QListWidget::item:hover {
                background: #353535;
            }
        """)
        self.template_list.currentItemChanged.connect(self.on_template_selected)
        left_panel.addWidget(self.template_list)
        
        # Buttons for list
        list_buttons = QHBoxLayout()
        
        self.btn_save_current = QPushButton("Save Current Pipeline")
        if HAS_QTAWESOME:
            self.btn_save_current.setIcon(qta.icon('fa5s.save', color='white'))
        self.btn_save_current.clicked.connect(self.save_current_pipeline)
        list_buttons.addWidget(self.btn_save_current)
        
        self.btn_delete = QPushButton("Delete")
        if HAS_QTAWESOME:
            self.btn_delete.setIcon(qta.icon('fa5s.trash', color='white'))
        self.btn_delete.clicked.connect(self.delete_template)
        self.btn_delete.setEnabled(False)
        list_buttons.addWidget(self.btn_delete)
        
        left_panel.addLayout(list_buttons)
        content_layout.addLayout(left_panel, 1)
        
        # Right side - Template details
        right_panel = QVBoxLayout()
        right_panel.setSpacing(10)
        
        details_label = QLabel("Template Details")
        details_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        right_panel.addWidget(details_label)
        
        # Name field
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLabel("Name:"))
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Template name...")
        name_layout.addWidget(self.name_edit)
        right_panel.addLayout(name_layout)
        
        # Description field
        right_panel.addWidget(QLabel("Description:"))
        self.desc_edit = QTextEdit()
        self.desc_edit.setPlaceholderText("Describe what this template does...")
        self.desc_edit.setMaximumHeight(80)
        right_panel.addWidget(self.desc_edit)
        
        # Pipeline preview
        right_panel.addWidget(QLabel("Pipeline Structure:"))
        self.pipeline_preview = QTextEdit()
        self.pipeline_preview.setReadOnly(True)
        self.pipeline_preview.setStyleSheet("""
            QTextEdit {
                background: #1e1e1e;
                border: 1px solid #404040;
                border-radius: 5px;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 11px;
            }
        """)
        right_panel.addWidget(self.pipeline_preview)
        
        # Action buttons
        action_buttons = QHBoxLayout()
        
        self.btn_rename = QPushButton("Rename")
        if HAS_QTAWESOME:
            self.btn_rename.setIcon(qta.icon('fa5s.edit', color='white'))
        self.btn_rename.clicked.connect(self.rename_template)
        self.btn_rename.setEnabled(False)
        action_buttons.addWidget(self.btn_rename)
        
        self.btn_update = QPushButton("Update Description")
        if HAS_QTAWESOME:
            self.btn_update.setIcon(qta.icon('fa5s.sync', color='white'))
        self.btn_update.clicked.connect(self.update_template)
        self.btn_update.setEnabled(False)
        action_buttons.addWidget(self.btn_update)
        
        self.btn_load = QPushButton("Load Template")
        if HAS_QTAWESOME:
            self.btn_load.setIcon(qta.icon('fa5s.download', color='white'))
        self.btn_load.clicked.connect(self.load_template)
        self.btn_load.setEnabled(False)
        action_buttons.addWidget(self.btn_load)
        
        right_panel.addLayout(action_buttons)
        content_layout.addLayout(right_panel, 2)
        
        layout.addLayout(content_layout)
        
        # Bottom buttons
        bottom_buttons = QHBoxLayout()
        bottom_buttons.addStretch()
        
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        bottom_buttons.addWidget(close_btn)
        
        layout.addLayout(bottom_buttons)
        
        self.setLayout(layout)
        self.populate_template_list()
    
    def populate_template_list(self):
        """Populate the template list"""
        self.template_list.clear()
        for tmpl in self.user_templates:
            item = QListWidgetItem(tmpl['name'])
            item.setData(Qt.UserRole, tmpl)
            self.template_list.addItem(item)
    
    def on_template_selected(self, current, previous):
        """Handle template selection"""
        if current:
            tmpl = current.data(Qt.UserRole)
            self.name_edit.setText(tmpl['name'])
            self.desc_edit.setPlainText(tmpl.get('description', ''))
            
            # Show pipeline structure
            pipeline_text = f"Nodes: {len(tmpl['nodes'])}\n"
            pipeline_text += f"Connections: {len(tmpl['connections'])}\n\n"
            pipeline_text += "Pipeline Flow:\n"
            for i, node in enumerate(tmpl['nodes'], 1):
                pipeline_text += f"{i}. {node['type']}\n"
            
            self.pipeline_preview.setPlainText(pipeline_text)
            
            # Enable buttons
            self.btn_delete.setEnabled(True)
            self.btn_rename.setEnabled(True)
            self.btn_update.setEnabled(True)
            self.btn_load.setEnabled(True)
        else:
            self.name_edit.clear()
            self.desc_edit.clear()
            self.pipeline_preview.clear()
            self.btn_delete.setEnabled(False)
            self.btn_rename.setEnabled(False)
            self.btn_update.setEnabled(False)
            self.btn_load.setEnabled(False)
    
    def save_current_pipeline(self):
        """Save current pipeline as a template"""
        if not self.parent_app:
            QMessageBox.warning(self, "Error", "No parent application found")
            return
        
        # Get all nodes from the graph
        nodes = self.parent_app.graph.all_nodes()
        if not nodes:
            QMessageBox.warning(self, "Empty Pipeline", "Cannot save an empty pipeline as a template")
            return
        
        # Ask for template name
        name, ok = QInputDialog.getText(self, "Save Template", "Enter template name:")
        if not ok or not name:
            return
        
        # Check if name already exists
        for tmpl in self.user_templates:
            if tmpl['name'] == name:
                reply = QMessageBox.question(
                    self, "Template Exists",
                    f"A template named '{name}' already exists. Overwrite?",
                    QMessageBox.Yes | QMessageBox.No
                )
                if reply == QMessageBox.No:
                    return
                else:
                    self.user_templates.remove(tmpl)
                    break
        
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
            
            # Get node type
            node_type = node.type_
            
            # Get node position
            pos = node.pos()
            
            # Get node properties
            props = {}
            for prop_name in node.model.properties.keys():
                try:
                    props[prop_name] = node.get_property(prop_name)
                except:
                    pass
            
            template['nodes'].append({
                "id": node_id,
                "type": node_type,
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
        self.user_templates.append(template)
        self.save_user_templates()
        self.populate_template_list()
        
        QMessageBox.information(self, "Success", f"Template '{name}' saved successfully!")
    
    def delete_template(self):
        """Delete selected template"""
        current = self.template_list.currentItem()
        if not current:
            return
        
        tmpl = current.data(Qt.UserRole)
        reply = QMessageBox.question(
            self, "Delete Template",
            f"Are you sure you want to delete '{tmpl['name']}'?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.user_templates.remove(tmpl)
            self.save_user_templates()
            self.populate_template_list()
            QMessageBox.information(self, "Success", "Template deleted")
    
    def rename_template(self):
        """Rename selected template"""
        current = self.template_list.currentItem()
        if not current:
            return
        
        tmpl = current.data(Qt.UserRole)
        new_name, ok = QInputDialog.getText(
            self, "Rename Template",
            "Enter new name:",
            text=tmpl['name']
        )
        
        if ok and new_name and new_name != tmpl['name']:
            # Check if new name already exists
            for t in self.user_templates:
                if t['name'] == new_name:
                    QMessageBox.warning(self, "Error", "A template with this name already exists")
                    return
            
            tmpl['name'] = new_name
            self.save_user_templates()
            self.populate_template_list()
            QMessageBox.information(self, "Success", "Template renamed")
    
    def update_template(self):
        """Update template description"""
        current = self.template_list.currentItem()
        if not current:
            return
        
        tmpl = current.data(Qt.UserRole)
        new_desc = self.desc_edit.toPlainText()
        
        tmpl['description'] = new_desc
        self.save_user_templates()
        QMessageBox.information(self, "Success", "Description updated")
    
    def load_template(self):
        """Load selected template into the graph"""
        current = self.template_list.currentItem()
        if not current or not self.parent_app:
            return
        
        tmpl = current.data(Qt.UserRole)
        
        reply = QMessageBox.question(
            self, "Load Template",
            f"Load template '{tmpl['name']}'?\nThis will clear the current pipeline.",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # Use the parent app's load_template_logic
            self.parent_app.graph.clear_session()
            node_map = {}
            
            for n_def in tmpl['nodes']:
                try:
                    node = self.parent_app.graph.create_node(
                        n_def['type'],
                        pos=n_def.get('pos', [0, 0])
                    )
                    for k, v in n_def.get('props', {}).items():
                        if node.has_property(k):
                            node.set_property(k, v)
                    node_map[n_def['id']] = node
                except Exception as e:
                    self.parent_app.log_panel.log(f"Error creating node: {e}", "red")
            
            for src, dst in tmpl['connections']:
                if src in node_map and dst in node_map:
                    s, d = node_map[src], node_map[dst]
                    if s.output_ports() and d.input_ports():
                        s.output_ports()[0].connect_to(d.input_ports()[0])
            
            self.parent_app.graph.auto_layout_nodes()
            self.parent_app.log_panel.log(f"Loaded template: {tmpl['name']}", "cyan")
            self.parent_app.mark_dirty()
            self.parent_app.fit_view()
            
            self.accept()
