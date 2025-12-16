"""
Theme Manager for Dark/Light Theme Toggle
"""

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QPalette, QColor
from PySide6.QtCore import Qt


class ThemeManager:
    """Manages application theme switching between dark and light modes."""
    
    DARK_THEME = "dark"
    LIGHT_THEME = "light"
    
    def __init__(self):
        self.current_theme = self.DARK_THEME
        self.themes = {
            self.DARK_THEME: self._get_dark_palette(),
            self.LIGHT_THEME: self._get_light_palette()
        }
        
        self.stylesheets = {
            self.DARK_THEME: self._get_dark_stylesheet(),
            self.LIGHT_THEME: self._get_light_stylesheet()
        }
    
    def apply_theme(self, app: QApplication, theme_name: str):
        """Apply theme to application."""
        if theme_name not in self.themes:
            theme_name = self.DARK_THEME
        
        self.current_theme = theme_name
        app.setPalette(self.themes[theme_name])
        app.setStyleSheet(self.stylesheets[theme_name])
    
    def toggle_theme(self, app: QApplication) -> str:
        """Toggle between dark and light theme."""
        new_theme = self.LIGHT_THEME if self.current_theme == self.DARK_THEME else self.DARK_THEME
        self.apply_theme(app, new_theme)
        return new_theme
    
    def get_current_theme(self) -> str:
        """Get current theme name."""
        return self.current_theme
    
    def _get_dark_palette(self) -> QPalette:
        """Create dark theme palette."""
        palette = QPalette()
        
        # Base colors
        palette.setColor(QPalette.Window, QColor(30, 30, 30))
        palette.setColor(QPalette.WindowText, QColor(240, 240, 240))
        palette.setColor(QPalette.Base, QColor(24, 24, 24))
        palette.setColor(QPalette.AlternateBase, QColor(42, 42, 42))
        palette.setColor(QPalette.ToolTipBase, QColor(40, 40, 40))
        palette.setColor(QPalette.ToolTipText, QColor(240, 240, 240))
        palette.setColor(QPalette.Text, QColor(240, 240, 240))
        palette.setColor(QPalette.Button, QColor(42, 42, 42))
        palette.setColor(QPalette.ButtonText, QColor(240, 240, 240))
        palette.setColor(QPalette.BrightText, QColor(255, 255, 255))
        palette.setColor(QPalette.Link, QColor(59, 130, 246))
        palette.setColor(QPalette.Highlight, QColor(59, 130, 246))
        palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
        
        # Disabled colors
        palette.setColor(QPalette.Disabled, QPalette.Text, QColor(120, 120, 120))
        palette.setColor(QPalette.Disabled, QPalette.ButtonText, QColor(120, 120, 120))
        
        return palette
    
    def _get_light_palette(self) -> QPalette:
        """Create light theme palette."""
        palette = QPalette()
        
        # Base colors
        palette.setColor(QPalette.Window, QColor(240, 240, 240))
        palette.setColor(QPalette.WindowText, QColor(30, 30, 30))
        palette.setColor(QPalette.Base, QColor(255, 255, 255))
        palette.setColor(QPalette.AlternateBase, QColor(245, 245, 245))
        palette.setColor(QPalette.ToolTipBase, QColor(255, 255, 220))
        palette.setColor(QPalette.ToolTipText, QColor(30, 30, 30))
        palette.setColor(QPalette.Text, QColor(30, 30, 30))
        palette.setColor(QPalette.Button, QColor(240, 240, 240))
        palette.setColor(QPalette.ButtonText, QColor(30, 30, 30))
        palette.setColor(QPalette.BrightText, QColor(255, 255, 255))
        palette.setColor(QPalette.Link, QColor(0, 102, 204))
        palette.setColor(QPalette.Highlight, QColor(0, 120, 215))
        palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
        
        # Disabled colors
        palette.setColor(QPalette.Disabled, QPalette.Text, QColor(150, 150, 150))
        palette.setColor(QPalette.Disabled, QPalette.ButtonText, QColor(150, 150, 150))
        
        return palette
    
    def _get_dark_stylesheet(self) -> str:
        """Get dark theme stylesheet."""
        return """
        /* Global dark theme */
        QMainWindow, QDialog {
            background-color: #1e1e1e;
            color: #f0f0f0;
        }
        
        QDockWidget {
            background-color: #2b2b2b;
            color: #f0f0f0;
            border: 1px solid #444;
        }
        
        QDockWidget::title {
            background-color: #3b3b3b;
            padding: 8px;
            border-bottom: 1px solid #555;
            color: #f0f0f0;
            font-weight: bold;
        }
        
        QDockWidget::close-button, QDockWidget::float-button {
            background-color: #4b4b4b;
            border: 1px solid #666;
            border-radius: 3px;
            padding: 2px;
        }
        
        QDockWidget::close-button:hover, QDockWidget::float-button:hover {
            background-color: #5b5b5b;
            border-color: #777;
        }
        
        QMenuBar {
            background-color: #2b2b2b;
            color: #f0f0f0;
            border-bottom: 1px solid #181818;
        }
        
        QMenuBar::item {
            background-color: transparent;
            padding: 4px 8px;
        }
        
        QMenuBar::item:selected {
            background-color: #3b82f6;
        }
        
        QMenu {
            background-color: #2b2b2b;
            color: #f0f0f0;
            border: 1px solid #444;
        }
        
        QMenu::item:selected {
            background-color: #3b82f6;
        }
        
        QTabWidget::pane {
            border: 1px solid #444;
            background-color: #1e1e1e;
        }
        
        QTabBar::tab {
            background-color: #2b2b2b;
            color: #b0b0b0;
            padding: 8px 16px;
            border: 1px solid #444;
            border-bottom: none;
        }
        
        QTabBar::tab:selected {
            background-color: #1e1e1e;
            color: #3b82f6;
            border-bottom: 2px solid #3b82f6;
        }
        
        QPushButton {
            background-color: #3b3b3b;
            color: #f0f0f0;
            border: 1px solid #555;
            padding: 6px 12px;
            border-radius: 4px;
        }
        
        QPushButton:hover {
            background-color: #4b4b4b;
            border-color: #666;
        }
        
        QPushButton:pressed {
            background-color: #2b2b2b;
        }
        
        QLineEdit, QTextEdit, QPlainTextEdit {
            background-color: #1e1e1e;
            color: #f0f0f0;
            border: 1px solid #444;
            padding: 4px;
            border-radius: 3px;
        }
        
        QLineEdit:focus, QTextEdit:focus {
            border-color: #3b82f6;
        }
        
        QScrollBar:vertical {
            background-color: #2b2b2b;
            width: 12px;
            border: none;
        }
        
        QScrollBar::handle:vertical {
            background-color: #555;
            border-radius: 6px;
            min-height: 20px;
        }
        
        QScrollBar::handle:vertical:hover {
            background-color: #666;
        }
        
        QScrollBar:horizontal {
            background-color: #2b2b2b;
            height: 12px;
            border: none;
        }
        
        QScrollBar::handle:horizontal {
            background-color: #555;
            border-radius: 6px;
            min-width: 20px;
        }
        
        QScrollBar::handle:horizontal:hover {
            background-color: #666;
        }
        
        QLabel {
            color: #f0f0f0;
        }
        
        QGroupBox {
            border: 1px solid #444;
            border-radius: 4px;
            margin-top: 8px;
            padding-top: 8px;
            color: #f0f0f0;
        }
        
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 8px;
            padding: 0 4px;
        }
        """
    
    def _get_light_stylesheet(self) -> str:
        """Get light theme stylesheet."""
        return """
        /* Global light theme */
        QMainWindow, QDialog {
            background-color: #f5f5f5;
            color: #1e1e1e;
        }
        
        QDockWidget {
            background-color: #ffffff;
            color: #1e1e1e;
            border: 1px solid #c0c0c0;
        }
        
        QDockWidget::title {
            background-color: #e8e8e8;
            padding: 8px;
            border-bottom: 1px solid #c0c0c0;
            color: #1e1e1e;
            font-weight: bold;
        }
        
        QDockWidget::close-button, QDockWidget::float-button {
            background-color: #d0d0d0;
            border: 1px solid #a0a0a0;
            border-radius: 3px;
            padding: 2px;
        }
        
        QDockWidget::close-button:hover, QDockWidget::float-button:hover {
            background-color: #c0c0c0;
            border-color: #808080;
        }
        
        QMenuBar {
            background-color: #f0f0f0;
            color: #1e1e1e;
            border-bottom: 1px solid #d0d0d0;
        }
        
        QMenuBar::item {
            background-color: transparent;
            padding: 4px 8px;
        }
        
        QMenuBar::item:selected {
            background-color: #0078d4;
            color: white;
        }
        
        QMenu {
            background-color: #ffffff;
            color: #1e1e1e;
            border: 1px solid #d0d0d0;
        }
        
        QMenu::item:selected {
            background-color: #0078d4;
            color: white;
        }
        
        QTabWidget::pane {
            border: 1px solid #d0d0d0;
            background-color: #ffffff;
        }
        
        QTabBar::tab {
            background-color: #e0e0e0;
            color: #606060;
            padding: 8px 16px;
            border: 1px solid #d0d0d0;
            border-bottom: none;
        }
        
        QTabBar::tab:selected {
            background-color: #ffffff;
            color: #0078d4;
            border-bottom: 2px solid #0078d4;
        }
        
        QPushButton {
            background-color: #e0e0e0;
            color: #1e1e1e;
            border: 1px solid #c0c0c0;
            padding: 6px 12px;
            border-radius: 4px;
        }
        
        QPushButton:hover {
            background-color: #d0d0d0;
            border-color: #a0a0a0;
        }
        
        QPushButton:pressed {
            background-color: #c0c0c0;
        }
        
        QLineEdit, QTextEdit, QPlainTextEdit {
            background-color: #ffffff;
            color: #1e1e1e;
            border: 1px solid #c0c0c0;
            padding: 4px;
            border-radius: 3px;
        }
        
        QLineEdit:focus, QTextEdit:focus {
            border-color: #0078d4;
        }
        
        QScrollBar:vertical {
            background-color: #f0f0f0;
            width: 12px;
            border: none;
        }
        
        QScrollBar::handle:vertical {
            background-color: #c0c0c0;
            border-radius: 6px;
            min-height: 20px;
        }
        
        QScrollBar::handle:vertical:hover {
            background-color: #a0a0a0;
        }
        
        QScrollBar:horizontal {
            background-color: #f0f0f0;
            height: 12px;
            border: none;
        }
        
        QScrollBar::handle:horizontal {
            background-color: #c0c0c0;
            border-radius: 6px;
            min-width: 20px;
        }
        
        QScrollBar::handle:horizontal:hover {
            background-color: #a0a0a0;
        }
        
        QLabel {
            color: #1e1e1e;
        }
        
        QGroupBox {
            border: 1px solid #c0c0c0;
            border-radius: 4px;
            margin-top: 8px;
            padding-top: 8px;
            color: #1e1e1e;
        }
        
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 8px;
            padding: 0 4px;
        }
        """


def get_theme_icon_color(theme_name: str) -> str:
    """Get appropriate icon color for theme."""
    return '#1e1e1e' if theme_name == ThemeManager.LIGHT_THEME else '#f0f0f0'
