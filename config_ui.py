"""
Configuration UI Components
Dialogs and widgets for configuration management and pipeline validation display.
"""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTabWidget, QWidget, QLabel,
    QPushButton, QCheckBox, QSpinBox, QComboBox, QGroupBox, QFormLayout,
    QListWidget, QListWidgetItem, QMessageBox, QFileDialog, QTextEdit,
    QScrollArea, QFrame
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QColor

from config_manager import ConfigManager, PreferencesDialog
from pipeline_validator import PipelineValidationEngine, ValidationIssue

try:
    import qtawesome as qta
    HAS_QTAWESOME = True
except ImportError:
    HAS_QTAWESOME = False


class PreferencesDialog(QDialog):
    """User preferences dialog."""
    
    preferences_changed = Signal()
    
    def __init__(self, config_manager: ConfigManager, parent=None):
        super().__init__(parent)
        self.config = config_manager
        self.setWindowTitle("Preferences")
        self.resize(700, 600)
        self.setup_ui()
        self.load_preferences()
        self.apply_styling()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # Title
        title = QLabel("⚙ Preferences")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Tab widget
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)
        
        # Create tabs
        self.create_general_tab()
        self.create_validation_tab()
        self.create_ui_tab()
        self.create_logging_tab()
        
        # Buttons
        button_layout = QHBoxLayout()
        
        btn_reset = QPushButton("Reset to Defaults")
        if HAS_QTAWESOME:
            btn_reset.setIcon(qta.icon('fa5s.undo', color='white'))
        btn_reset.clicked.connect(self.reset_to_defaults)
        
        btn_export = QPushButton("Export Settings")
        if HAS_QTAWESOME:
            btn_export.setIcon(qta.icon('fa5s.file-export', color='white'))
        btn_export.clicked.connect(self.export_settings)
        
        btn_import = QPushButton("Import Settings")
        if HAS_QTAWESOME:
            btn_import.setIcon(qta.icon('fa5s.file-import', color='white'))
        btn_import.clicked.connect(self.import_settings)
        
        btn_cancel = QPushButton("Cancel")
        btn_cancel.clicked.connect(self.reject)
        
        btn_apply = QPushButton("Apply")
        if HAS_QTAWESOME:
            btn_apply.setIcon(qta.icon('fa5s.check', color='white'))
        btn_apply.clicked.connect(self.apply_preferences)
        
        button_layout.addWidget(btn_reset)
        button_layout.addWidget(btn_export)
        button_layout.addWidget(btn_import)
        button_layout.addStretch()
        button_layout.addWidget(btn_cancel)
        button_layout.addWidget(btn_apply)
        layout.addLayout(button_layout)
    
    def create_general_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        tab.setLayout(layout)
        
        # Auto-save group
        autosave_group = QGroupBox("Auto-Save")
        autosave_layout = QFormLayout()
        
        self.auto_save_enabled = QCheckBox()
        autosave_layout.addRow("Enable Auto-Save:", self.auto_save_enabled)
        
        self.auto_save_interval = QSpinBox()
        self.auto_save_interval.setRange(30, 3600)
        self.auto_save_interval.setSuffix(" seconds")
        autosave_layout.addRow("Interval:", self.auto_save_interval)
        
        autosave_group.setLayout(autosave_layout)
        layout.addWidget(autosave_group)
        
        # Recent files group
        recent_group = QGroupBox("Recent Files")
        recent_layout = QFormLayout()
        
        self.max_recent_files = QSpinBox()
        self.max_recent_files.setRange(5, 50)
        recent_layout.addRow("Maximum Count:", self.max_recent_files)
        
        btn_clear_recent = QPushButton("Clear Recent Files")
        btn_clear_recent.clicked.connect(self.clear_recent_files)
        recent_layout.addRow("", btn_clear_recent)
        
        recent_group.setLayout(recent_layout)
        layout.addWidget(recent_group)
        
        layout.addStretch()
        self.tabs.addTab(tab, "General")
    
    def create_validation_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        tab.setLayout(layout)
        
        validation_group = QGroupBox("Pipeline Validation")
        validation_layout = QVBoxLayout()
        
        self.validation_enabled = QCheckBox("Enable pipeline validation before execution")
        validation_layout.addWidget(self.validation_enabled)
        
        self.validation_warnings_as_errors = QCheckBox("Treat warnings as errors")
        validation_layout.addWidget(self.validation_warnings_as_errors)
        
        self.check_file_size = QCheckBox("Check file sizes and warn for large files")
        validation_layout.addWidget(self.check_file_size)
        
        self.check_memory = QCheckBox("Check available system memory")
        validation_layout.addWidget(self.check_memory)
        
        validation_group.setLayout(validation_layout)
        layout.addWidget(validation_group)
        
        layout.addStretch()
        self.tabs.addTab(tab, "Validation")
    
    def create_ui_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        tab.setLayout(layout)
        
        # Theme
        theme_group = QGroupBox("Appearance")
        theme_layout = QFormLayout()
        
        self.theme = QComboBox()
        self.theme.addItems(["dark", "light"])
        theme_layout.addRow("Theme:", self.theme)
        
        theme_group.setLayout(theme_layout)
        layout.addWidget(theme_group)
        
        # Canvas
        canvas_group = QGroupBox("Canvas")
        canvas_layout = QVBoxLayout()
        
        self.show_grid = QCheckBox("Show grid on canvas")
        canvas_layout.addWidget(self.show_grid)
        
        self.snap_to_grid = QCheckBox("Snap nodes to grid")
        canvas_layout.addWidget(self.snap_to_grid)
        
        self.show_node_tooltips = QCheckBox("Show node tooltips")
        canvas_layout.addWidget(self.show_node_tooltips)
        
        canvas_group.setLayout(canvas_layout)
        layout.addWidget(canvas_group)
        
        layout.addStretch()
        self.tabs.addTab(tab, "UI")
    
    def create_logging_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        tab.setLayout(layout)
        
        logging_group = QGroupBox("Logging")
        logging_layout = QFormLayout()
        
        self.logging_enabled = QCheckBox()
        logging_layout.addRow("Enable Logging:", self.logging_enabled)
        
        self.logging_level = QComboBox()
        self.logging_level.addItems(["DEBUG", "INFO", "WARNING", "ERROR"])
        logging_layout.addRow("Log Level:", self.logging_level)
        
        self.log_retention_days = QSpinBox()
        self.log_retention_days.setRange(1, 365)
        self.log_retention_days.setSuffix(" days")
        logging_layout.addRow("Retention:", self.log_retention_days)
        
        logging_group.setLayout(logging_layout)
        layout.addWidget(logging_group)
        
        layout.addStretch()
        self.tabs.addTab(tab, "Logging")
    
    def load_preferences(self):
        """Load preferences from config manager."""
        self.auto_save_enabled.setChecked(self.config.get_auto_save_enabled())
        self.auto_save_interval.setValue(self.config.get_auto_save_interval())
        self.max_recent_files.setValue(self.config.settings.value("pipeline/max_recent_files", 10, type=int))
        
        self.validation_enabled.setChecked(self.config.get_validation_enabled())
        
        # Convert to bool to avoid TypeError
        warnings_as_errors = self.config.get_preference("validation_warnings_as_errors", False)
        self.validation_warnings_as_errors.setChecked(bool(warnings_as_errors) if warnings_as_errors not in [True, False] else warnings_as_errors)
        
        check_size = self.config.get_preference("check_file_size", True)
        self.check_file_size.setChecked(bool(check_size) if check_size not in [True, False] else check_size)
        
        check_mem = self.config.get_preference("check_memory", True)
        self.check_memory.setChecked(bool(check_mem) if check_mem not in [True, False] else check_mem)
        
        self.theme.setCurrentText(self.config.get_theme())
        self.show_grid.setChecked(self.config.get_show_grid())
        self.snap_to_grid.setChecked(self.config.get_snap_to_grid())
        
        show_tooltips = self.config.get_preference("show_node_tooltips", True)
        self.show_node_tooltips.setChecked(bool(show_tooltips) if show_tooltips not in [True, False] else show_tooltips)
        
        self.logging_enabled.setChecked(
            self.config.settings.value("logging/enabled", True, type=bool)
        )
        self.logging_level.setCurrentText(
            self.config.settings.value("logging/level", "INFO", type=str)
        )
        
        retention = self.config.get_preference("log_retention_days", 30)
        self.log_retention_days.setValue(int(retention) if isinstance(retention, (int, str)) else 30)
    
    def apply_preferences(self):
        """Save preferences to config manager."""
        self.config.set_auto_save_enabled(self.auto_save_enabled.isChecked())
        self.config.set_auto_save_interval(self.auto_save_interval.value())
        self.config.settings.setValue("pipeline/max_recent_files", self.max_recent_files.value())
        
        self.config.set_validation_enabled(self.validation_enabled.isChecked())
        self.config.set_preference("validation_warnings_as_errors", self.validation_warnings_as_errors.isChecked())
        self.config.set_preference("check_file_size", self.check_file_size.isChecked())
        self.config.set_preference("check_memory", self.check_memory.isChecked())
        
        self.config.set_theme(self.theme.currentText())
        self.config.set_show_grid(self.show_grid.isChecked())
        self.config.set_snap_to_grid(self.snap_to_grid.isChecked())
        self.config.set_preference("show_node_tooltips", self.show_node_tooltips.isChecked())
        
        self.config.settings.setValue("logging/enabled", self.logging_enabled.isChecked())
        self.config.settings.setValue("logging/level", self.logging_level.currentText())
        self.config.set_preference("log_retention_days", self.log_retention_days.value())
        
        self.preferences_changed.emit()
        self.accept()
    
    def reset_to_defaults(self):
        """Reset all preferences to defaults."""
        reply = QMessageBox.question(
            self,
            "Reset to Defaults",
            "Are you sure you want to reset all preferences to default values?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.config.reset_to_defaults()
            self.load_preferences()
            QMessageBox.information(self, "Reset Complete", "Preferences have been reset to defaults.")
    
    def export_settings(self):
        """Export settings to file."""
        filepath, _ = QFileDialog.getSaveFileName(
            self,
            "Export Settings",
            "pdal_settings.json",
            "JSON Files (*.json)"
        )
        
        if filepath:
            if self.config.export_settings(filepath):
                QMessageBox.information(self, "Export Successful", f"Settings exported to:\n{filepath}")
            else:
                QMessageBox.critical(self, "Export Failed", "Failed to export settings.")
    
    def import_settings(self):
        """Import settings from file."""
        filepath, _ = QFileDialog.getOpenFileName(
            self,
            "Import Settings",
            "",
            "JSON Files (*.json)"
        )
        
        if filepath:
            if self.config.import_settings(filepath):
                self.load_preferences()
                QMessageBox.information(self, "Import Successful", "Settings imported successfully.")
            else:
                QMessageBox.critical(self, "Import Failed", "Failed to import settings.")
    
    def clear_recent_files(self):
        """Clear recent files list."""
        self.config.clear_recent_files()
        QMessageBox.information(self, "Cleared", "Recent files list has been cleared.")
    
    def apply_styling(self):
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #0a1628,
                    stop:0.5 #132840,
                    stop:1 #0a1628
                );
                color: #e8f0ff;
            }
            QTabWidget::pane {
                border: 1px solid #2d5a8c;
                background: rgba(30, 30, 50, 0.6);
                border-radius: 4px;
            }
            QTabBar::tab {
                background: rgba(30, 40, 60, 0.8);
                color: #94a3b8;
                padding: 8px 20px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background: rgba(37, 99, 235, 0.6);
                color: white;
            }
            QGroupBox {
                border: 1px solid #2d5a8c;
                border-radius: 6px;
                margin-top: 10px;
                padding-top: 10px;
                color: #e8f0ff;
                font-weight: bold;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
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
        """)


class ValidationResultsDialog(QDialog):
    """Dialog to display pipeline validation results."""
    
    def __init__(self, validation_report: dict, parent=None):
        super().__init__(parent)
        self.report = validation_report
        self.setWindowTitle("Pipeline Validation Results")
        self.resize(750, 550)
        self.setup_ui()
        self.apply_styling()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # Title and summary
        title = QLabel("🔍 Pipeline Validation")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Summary
        summary_label = QLabel(self.report['summary'])
        summary_label.setWordWrap(True)
        layout.addWidget(summary_label)
        
        # Statistics
        stats = QLabel(
            f"Total Issues: {self.report['total_issues']} | "
            f"Errors: {self.report['errors']} | "
            f"Warnings: {self.report['warnings']} | "
            f"Info: {self.report['info']}"
        )
        layout.addWidget(stats)
        
        # Issues list
        self.issues_text = QTextEdit()
        self.issues_text.setReadOnly(True)
        self.populate_issues()
        layout.addWidget(self.issues_text)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        if self.report['can_run']:
            btn_run = QPushButton("Run Pipeline")
            if HAS_QTAWESOME:
                btn_run.setIcon(qta.icon('fa5s.play', color='white'))
            btn_run.clicked.connect(self.accept)
            button_layout.addWidget(btn_run)
        
        btn_cancel = QPushButton("Cancel")
        if HAS_QTAWESOME:
            btn_cancel.setIcon(qta.icon('fa5s.times', color='white'))
        btn_cancel.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(btn_cancel)
        layout.addLayout(button_layout)
    
    def populate_issues(self):
        """Populate issues text area."""
        html_parts = ['<html><body style="font-family: Consolas, monospace;">']
        
        for issue in self.report['issues']:
            if issue.severity == ValidationIssue.SEVERITY_ERROR:
                color = '#f44336'
                icon = '❌'
            elif issue.severity == ValidationIssue.SEVERITY_WARNING:
                color = '#ff9800'
                icon = '⚠'
            else:
                color = '#4caf50'
                icon = 'ℹ'
            
            html_parts.append(f'<div style="margin: 8px 0; color: {color};">')
            html_parts.append(f'<b>{icon} {issue.severity.upper()}</b>: {issue.message}')
            
            if issue.node_id:
                html_parts.append(f'<br><span style="color: #888; font-size: 11px;">Node: {issue.node_id}</span>')
            
            if issue.parameter:
                html_parts.append(f'<br><span style="color: #888; font-size: 11px;">Parameter: {issue.parameter}</span>')
            
            if issue.details:
                html_parts.append('<br><span style="color: #888; font-size: 10px;">')
                for key, value in issue.details.items():
                    html_parts.append(f'{key}: {value} ')
                html_parts.append('</span>')
            
            html_parts.append('</div>')
        
        html_parts.append('</body></html>')
        self.issues_text.setHtml(''.join(html_parts))
    
    def apply_styling(self):
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #0a1628,
                    stop:0.5 #132840,
                    stop:1 #0a1628
                );
                color: #e8f0ff;
            }
            QTextEdit {
                background: rgba(30, 30, 50, 0.8);
                border: 1px solid #2d5a8c;
                border-radius: 4px;
                color: #e8f0ff;
                padding: 10px;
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
                min-width: 120px;
            }
            QPushButton:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #3b82f6,
                    stop:1 #2563eb
                );
            }
        """)
