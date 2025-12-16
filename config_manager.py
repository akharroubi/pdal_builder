"""
Configuration Management System
Handles user preferences, settings persistence, recent files, and custom templates.
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
from PySide6.QtCore import QSettings, QPoint, QSize


class ConfigManager:
    """Manages application configuration and user preferences."""
    
    def __init__(self, app_name: str = "PDALPipelineBuilder", org_name: str = "GeoTools"):
        self.app_name = app_name
        self.org_name = org_name
        self.settings = QSettings(org_name, app_name)
        
        # Paths
        self.config_dir = Path.home() / ".pdal_pipeline_builder"
        self.config_dir.mkdir(exist_ok=True)
        
        self.recent_files_path = self.config_dir / "recent_files.json"
        self.templates_path = self.config_dir / "custom_templates.json"
        self.defaults_path = self.config_dir / "default_parameters.json"
        
        # Initialize defaults
        self._initialize_defaults()
    
    def _initialize_defaults(self):
        """Initialize default settings if they don't exist."""
        if not self.settings.contains("ui/theme"):
            self.settings.setValue("ui/theme", "dark")
        if not self.settings.contains("pipeline/max_recent_files"):
            self.settings.setValue("pipeline/max_recent_files", 10)
        if not self.settings.contains("pipeline/auto_save_interval"):
            self.settings.setValue("pipeline/auto_save_interval", 300)  # 5 minutes
        if not self.settings.contains("validation/enabled"):
            self.settings.setValue("validation/enabled", True)
        if not self.settings.contains("logging/enabled"):
            self.settings.setValue("logging/enabled", True)
        if not self.settings.contains("logging/level"):
            self.settings.setValue("logging/level", "INFO")
    
    # ==================== Window Settings ====================
    
    def save_window_geometry(self, window_name: str, geometry: bytes):
        """Save window geometry."""
        self.settings.setValue(f"window/{window_name}/geometry", geometry)
    
    def restore_window_geometry(self, window_name: str) -> Optional[bytes]:
        """Restore window geometry."""
        return self.settings.value(f"window/{window_name}/geometry")
    
    def save_window_state(self, window_name: str, state: bytes):
        """Save window state (docks, toolbars, etc.)."""
        self.settings.setValue(f"window/{window_name}/state", state)
    
    def restore_window_state(self, window_name: str) -> Optional[bytes]:
        """Restore window state."""
        return self.settings.value(f"window/{window_name}/state")
    
    def save_splitter_state(self, splitter_name: str, state: bytes):
        """Save splitter state."""
        self.settings.setValue(f"splitter/{splitter_name}", state)
    
    def restore_splitter_state(self, splitter_name: str) -> Optional[bytes]:
        """Restore splitter state."""
        return self.settings.value(f"splitter/{splitter_name}")
    
    # ==================== Recent Files ====================
    
    def add_recent_file(self, filepath: str):
        """Add a file to recent files list."""
        recent = self.get_recent_files()
        
        # Remove if already exists
        if filepath in recent:
            recent.remove(filepath)
        
        # Add to beginning
        recent.insert(0, filepath)
        
        # Limit size
        max_recent = self.settings.value("pipeline/max_recent_files", 10, type=int)
        recent = recent[:max_recent]
        
        # Save
        self._save_recent_files(recent)
    
    def get_recent_files(self) -> List[str]:
        """Get list of recent files."""
        if not self.recent_files_path.exists():
            return []
        
        try:
            with open(self.recent_files_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Filter out files that no longer exist
                existing_files = [f for f in data.get('files', []) if os.path.exists(f)]
                return existing_files
        except:
            return []
    
    def _save_recent_files(self, files: List[str]):
        """Save recent files list."""
        try:
            with open(self.recent_files_path, 'w', encoding='utf-8') as f:
                json.dump({
                    'files': files,
                    'last_updated': datetime.now().isoformat()
                }, f, indent=2)
        except Exception as e:
            print(f"Error saving recent files: {e}")
    
    def clear_recent_files(self):
        """Clear recent files list."""
        self._save_recent_files([])
    
    # ==================== User Preferences ====================
    
    def set_preference(self, key: str, value: Any):
        """Set a user preference."""
        self.settings.setValue(f"preferences/{key}", value)
    
    def get_preference(self, key: str, default: Any = None) -> Any:
        """Get a user preference."""
        return self.settings.value(f"preferences/{key}", default)
    
    def get_all_preferences(self) -> Dict[str, Any]:
        """Get all user preferences."""
        self.settings.beginGroup("preferences")
        keys = self.settings.allKeys()
        prefs = {key: self.settings.value(key) for key in keys}
        self.settings.endGroup()
        return prefs
    
    # ==================== Default Parameters ====================
    
    def save_default_parameters(self, stage_type: str, params: Dict[str, Any]):
        """Save default parameters for a stage type."""
        defaults = self._load_defaults()
        defaults[stage_type] = {
            'params': params,
            'updated': datetime.now().isoformat()
        }
        self._save_defaults(defaults)
    
    def get_default_parameters(self, stage_type: str) -> Optional[Dict[str, Any]]:
        """Get default parameters for a stage type."""
        defaults = self._load_defaults()
        if stage_type in defaults:
            return defaults[stage_type].get('params')
        return None
    
    def _load_defaults(self) -> Dict:
        """Load default parameters from file."""
        if not self.defaults_path.exists():
            return {}
        
        try:
            with open(self.defaults_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    
    def _save_defaults(self, defaults: Dict):
        """Save default parameters to file."""
        try:
            with open(self.defaults_path, 'w', encoding='utf-8') as f:
                json.dump(defaults, f, indent=2)
        except Exception as e:
            print(f"Error saving defaults: {e}")
    
    # ==================== Custom Templates ====================
    
    def save_custom_template(self, name: str, description: str, nodes: List[Dict], connections: List[tuple]):
        """Save a custom pipeline template."""
        templates = self._load_templates()
        
        templates[name] = {
            'name': name,
            'description': description,
            'nodes': nodes,
            'connections': connections,
            'created': datetime.now().isoformat(),
            'category': 'custom'
        }
        
        self._save_templates(templates)
    
    def get_custom_templates(self) -> Dict[str, Dict]:
        """Get all custom templates."""
        return self._load_templates()
    
    def delete_custom_template(self, name: str):
        """Delete a custom template."""
        templates = self._load_templates()
        if name in templates:
            del templates[name]
            self._save_templates(templates)
    
    def _load_templates(self) -> Dict:
        """Load custom templates from file."""
        if not self.templates_path.exists():
            return {}
        
        try:
            with open(self.templates_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    
    def _save_templates(self, templates: Dict):
        """Save custom templates to file."""
        try:
            with open(self.templates_path, 'w', encoding='utf-8') as f:
                json.dump(templates, f, indent=2)
        except Exception as e:
            print(f"Error saving templates: {e}")
    
    # ==================== Pipeline Settings ====================
    
    def get_auto_save_enabled(self) -> bool:
        """Check if auto-save is enabled."""
        return self.settings.value("pipeline/auto_save_enabled", True, type=bool)
    
    def set_auto_save_enabled(self, enabled: bool):
        """Set auto-save enabled state."""
        self.settings.setValue("pipeline/auto_save_enabled", enabled)
    
    def get_auto_save_interval(self) -> int:
        """Get auto-save interval in seconds."""
        return self.settings.value("pipeline/auto_save_interval", 300, type=int)
    
    def set_auto_save_interval(self, seconds: int):
        """Set auto-save interval."""
        self.settings.setValue("pipeline/auto_save_interval", seconds)
    
    def get_validation_enabled(self) -> bool:
        """Check if validation is enabled."""
        return self.settings.value("validation/enabled", True, type=bool)
    
    def set_validation_enabled(self, enabled: bool):
        """Set validation enabled state."""
        self.settings.setValue("validation/enabled", enabled)
    
    # ==================== UI Settings ====================
    
    def get_theme(self) -> str:
        """Get UI theme."""
        return self.settings.value("ui/theme", "dark", type=str)
    
    def set_theme(self, theme: str):
        """Set UI theme."""
        self.settings.setValue("ui/theme", theme)
    
    def get_show_grid(self) -> bool:
        """Check if grid should be shown."""
        return self.settings.value("ui/show_grid", True, type=bool)
    
    def set_show_grid(self, show: bool):
        """Set grid visibility."""
        self.settings.setValue("ui/show_grid", show)
    
    def get_snap_to_grid(self) -> bool:
        """Check if snap to grid is enabled."""
        return self.settings.value("ui/snap_to_grid", False, type=bool)
    
    def set_snap_to_grid(self, snap: bool):
        """Set snap to grid."""
        self.settings.setValue("ui/snap_to_grid", snap)
    
    # ==================== Export / Import ====================
    
    def export_settings(self, filepath: str) -> bool:
        """Export all settings to a file."""
        try:
            export_data = {
                'preferences': self.get_all_preferences(),
                'recent_files': self.get_recent_files(),
                'custom_templates': self.get_custom_templates(),
                'default_parameters': self._load_defaults(),
                'exported': datetime.now().isoformat()
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2)
            
            return True
        except Exception as e:
            print(f"Error exporting settings: {e}")
            return False
    
    def import_settings(self, filepath: str) -> bool:
        """Import settings from a file."""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                import_data = json.load(f)
            
            # Import preferences
            if 'preferences' in import_data:
                for key, value in import_data['preferences'].items():
                    self.set_preference(key, value)
            
            # Import custom templates
            if 'custom_templates' in import_data:
                self._save_templates(import_data['custom_templates'])
            
            # Import default parameters
            if 'default_parameters' in import_data:
                self._save_defaults(import_data['default_parameters'])
            
            return True
        except Exception as e:
            print(f"Error importing settings: {e}")
            return False
    
    # ==================== Workspace Layouts ====================
    
    def save_workspace_layout(self, name: str, layout_data: Dict):
        """Save a custom workspace layout."""
        self.settings.beginGroup("workspaces")
        self.settings.setValue(name, json.dumps(layout_data))
        self.settings.endGroup()
    
    def get_workspace_layout(self, name: str) -> Optional[Dict]:
        """Get a workspace layout."""
        self.settings.beginGroup("workspaces")
        layout_json = self.settings.value(name)
        self.settings.endGroup()
        
        if layout_json:
            try:
                return json.loads(layout_json)
            except:
                return None
        return None
    
    def get_all_workspace_layouts(self) -> List[str]:
        """Get names of all saved workspace layouts."""
        self.settings.beginGroup("workspaces")
        layouts = self.settings.childKeys()
        self.settings.endGroup()
        return layouts
    
    def delete_workspace_layout(self, name: str):
        """Delete a workspace layout."""
        self.settings.beginGroup("workspaces")
        self.settings.remove(name)
        self.settings.endGroup()
    
    # ==================== Utility ====================
    
    def reset_to_defaults(self):
        """Reset all settings to defaults."""
        self.settings.clear()
        self._initialize_defaults()
        self.clear_recent_files()
    
    def get_config_directory(self) -> Path:
        """Get configuration directory path."""
        return self.config_dir


class PreferencesDialog:
    """Helper class to build preferences UI (to be used in main application)."""
    
    @staticmethod
    def get_preference_schema() -> Dict:
        """Get schema for preferences UI."""
        return {
            "General": [
                {
                    "key": "auto_save_enabled",
                    "label": "Enable Auto-Save",
                    "type": "bool",
                    "default": True,
                    "help": "Automatically save project at regular intervals"
                },
                {
                    "key": "auto_save_interval",
                    "label": "Auto-Save Interval (seconds)",
                    "type": "int",
                    "default": 300,
                    "min": 30,
                    "max": 3600,
                    "help": "Time between auto-saves"
                },
                {
                    "key": "max_recent_files",
                    "label": "Recent Files Count",
                    "type": "int",
                    "default": 10,
                    "min": 5,
                    "max": 50,
                    "help": "Number of recent files to remember"
                }
            ],
            "Validation": [
                {
                    "key": "validation_enabled",
                    "label": "Enable Pipeline Validation",
                    "type": "bool",
                    "default": True,
                    "help": "Validate pipeline before execution"
                },
                {
                    "key": "validation_warnings_as_errors",
                    "label": "Treat Warnings as Errors",
                    "type": "bool",
                    "default": False,
                    "help": "Block pipeline execution on warnings"
                },
                {
                    "key": "check_file_size",
                    "label": "Check File Size",
                    "type": "bool",
                    "default": True,
                    "help": "Warn about large files"
                }
            ],
            "UI": [
                {
                    "key": "theme",
                    "label": "Theme",
                    "type": "select",
                    "options": ["dark", "light"],
                    "default": "dark",
                    "help": "Application theme"
                },
                {
                    "key": "show_grid",
                    "label": "Show Grid",
                    "type": "bool",
                    "default": True,
                    "help": "Display grid on canvas"
                },
                {
                    "key": "snap_to_grid",
                    "label": "Snap to Grid",
                    "type": "bool",
                    "default": False,
                    "help": "Snap nodes to grid"
                },
                {
                    "key": "show_node_tooltips",
                    "label": "Show Node Tooltips",
                    "type": "bool",
                    "default": True,
                    "help": "Display tooltips when hovering over nodes"
                }
            ],
            "Logging": [
                {
                    "key": "logging_enabled",
                    "label": "Enable Logging",
                    "type": "bool",
                    "default": True,
                    "help": "Write logs to file"
                },
                {
                    "key": "logging_level",
                    "label": "Log Level",
                    "type": "select",
                    "options": ["DEBUG", "INFO", "WARNING", "ERROR"],
                    "default": "INFO",
                    "help": "Minimum log level to record"
                },
                {
                    "key": "log_retention_days",
                    "label": "Log Retention (days)",
                    "type": "int",
                    "default": 30,
                    "min": 1,
                    "max": 365,
                    "help": "Days to keep old log files"
                }
            ]
        }
