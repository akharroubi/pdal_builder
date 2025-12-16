"""
ParaView-Inspired Professional Theme for PDAL Pipeline Builder
Implements the modern, clean aesthetic of ParaView with dark mode
"""
from PySide6.QtGui import QColor, QPalette, QFont
from PySide6.QtWidgets import QApplication

class ParaViewTheme:
    """
    Professional theme inspired by ParaView's modern interface
    Color scheme: Dark grays with blue accents
    """
    
    # --- ParaView Color Palette ---
    # Background colors
    BG_DARKEST       = "#2b2b2b"  # Main background
    BG_DARK          = "#353535"  # Panels
    BG_MEDIUM        = "#404040"  # Headers
    BG_LIGHT         = "#4a4a4a"  # Hover states
    
    # Accent colors (ParaView blue)
    ACCENT_PRIMARY   = "#4da6ff"  # Bright blue
    ACCENT_HOVER     = "#66b3ff"  # Lighter blue
    ACCENT_PRESSED   = "#3399ff"  # Darker blue
    ACCENT_DARK      = "#2d7db8"  # Deep blue
    
    # Status colors
    SUCCESS          = "#5cb85c"  # Green
    WARNING          = "#f0ad4e"  # Orange
    DANGER           = "#d9534f"  # Red
    INFO             = "#5bc0de"  # Cyan
    
    # Border colors
    BORDER_NORMAL    = "#555555"
    BORDER_FOCUS     = "#4da6ff"
    BORDER_DISABLED  = "#3a3a3a"
    
    # Text colors
    TEXT_PRIMARY     = "#e8e8e8"
    TEXT_SECONDARY   = "#b0b0b0"
    TEXT_DISABLED    = "#707070"
    TEXT_HIGHLIGHT   = "#ffffff"
    
    # Node graph colors
    NODE_READER      = "#5cb85c"  # Green
    NODE_FILTER      = "#4da6ff"  # Blue
    NODE_WRITER      = "#f0ad4e"  # Orange
    
    @staticmethod
    def apply(app: QApplication):
        """Apply the ParaView-inspired theme to the application"""
        app.setStyle('Fusion')
        
        # Set up palette
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor(ParaViewTheme.BG_DARK))
        palette.setColor(QPalette.WindowText, QColor(ParaViewTheme.TEXT_PRIMARY))
        palette.setColor(QPalette.Base, QColor(ParaViewTheme.BG_DARKEST))
        palette.setColor(QPalette.AlternateBase, QColor(ParaViewTheme.BG_MEDIUM))
        palette.setColor(QPalette.ToolTipBase, QColor(ParaViewTheme.BG_MEDIUM))
        palette.setColor(QPalette.ToolTipText, QColor(ParaViewTheme.TEXT_PRIMARY))
        palette.setColor(QPalette.Text, QColor(ParaViewTheme.TEXT_PRIMARY))
        palette.setColor(QPalette.Button, QColor(ParaViewTheme.BG_MEDIUM))
        palette.setColor(QPalette.ButtonText, QColor(ParaViewTheme.TEXT_PRIMARY))
        palette.setColor(QPalette.Link, QColor(ParaViewTheme.ACCENT_PRIMARY))
        palette.setColor(QPalette.Highlight, QColor(ParaViewTheme.ACCENT_PRIMARY))
        palette.setColor(QPalette.HighlightedText, QColor(ParaViewTheme.TEXT_HIGHLIGHT))
        palette.setColor(QPalette.Disabled, QPalette.Text, QColor(ParaViewTheme.TEXT_DISABLED))
        palette.setColor(QPalette.Disabled, QPalette.ButtonText, QColor(ParaViewTheme.TEXT_DISABLED))
        app.setPalette(palette)
        
        # Set modern font
        font = QFont("Segoe UI", 9)
        app.setFont(font)
        
        # Apply comprehensive stylesheet
        app.setStyleSheet(f"""
            /* === GLOBAL === */
            * {{
                outline: none;
            }}
            
            QWidget {{
                color: {ParaViewTheme.TEXT_PRIMARY};
                background-color: {ParaViewTheme.BG_DARK};
                selection-background-color: {ParaViewTheme.ACCENT_PRIMARY};
                selection-color: {ParaViewTheme.TEXT_HIGHLIGHT};
            }}
            
            QMainWindow {{
                background-color: {ParaViewTheme.BG_DARKEST};
            }}
            
            /* === TOOLBAR === */
            QToolBar {{
                background-color: {ParaViewTheme.BG_MEDIUM};
                border: none;
                border-bottom: 1px solid {ParaViewTheme.BORDER_NORMAL};
                spacing: 4px;
                padding: 4px;
            }}
            
            QToolBar::separator {{
                background-color: {ParaViewTheme.BORDER_NORMAL};
                width: 1px;
                margin: 4px 8px;
            }}
            
            QToolButton {{
                background-color: transparent;
                border: 1px solid transparent;
                border-radius: 3px;
                padding: 6px;
                margin: 2px;
            }}
            
            QToolButton:hover {{
                background-color: {ParaViewTheme.BG_LIGHT};
                border: 1px solid {ParaViewTheme.BORDER_NORMAL};
            }}
            
            QToolButton:pressed {{
                background-color: {ParaViewTheme.ACCENT_PRESSED};
                border: 1px solid {ParaViewTheme.ACCENT_PRIMARY};
            }}
            
            QToolButton:checked {{
                background-color: {ParaViewTheme.ACCENT_DARK};
                border: 1px solid {ParaViewTheme.ACCENT_PRIMARY};
            }}
            
            /* === BUTTONS === */
            QPushButton {{
                background-color: {ParaViewTheme.BG_MEDIUM};
                border: 1px solid {ParaViewTheme.BORDER_NORMAL};
                border-radius: 3px;
                color: {ParaViewTheme.TEXT_PRIMARY};
                padding: 6px 16px;
                font-weight: 500;
            }}
            
            QPushButton:hover {{
                background-color: {ParaViewTheme.BG_LIGHT};
                border: 1px solid {ParaViewTheme.BORDER_FOCUS};
            }}
            
            QPushButton:pressed {{
                background-color: {ParaViewTheme.ACCENT_PRESSED};
                border: 1px solid {ParaViewTheme.ACCENT_PRIMARY};
            }}
            
            QPushButton:disabled {{
                background-color: {ParaViewTheme.BG_DARK};
                color: {ParaViewTheme.TEXT_DISABLED};
                border: 1px solid {ParaViewTheme.BORDER_DISABLED};
            }}
            
            /* Primary action buttons */
            QPushButton[primary="true"] {{
                background-color: {ParaViewTheme.ACCENT_PRIMARY};
                border: 1px solid {ParaViewTheme.ACCENT_PRIMARY};
                color: {ParaViewTheme.TEXT_HIGHLIGHT};
                font-weight: 600;
            }}
            
            QPushButton[primary="true"]:hover {{
                background-color: {ParaViewTheme.ACCENT_HOVER};
            }}
            
            QPushButton[primary="true"]:pressed {{
                background-color: {ParaViewTheme.ACCENT_PRESSED};
            }}
            
            /* === INPUT FIELDS === */
            QLineEdit, QSpinBox, QDoubleSpinBox {{
                background-color: {ParaViewTheme.BG_DARKEST};
                border: 1px solid {ParaViewTheme.BORDER_NORMAL};
                border-radius: 2px;
                padding: 5px 8px;
                color: {ParaViewTheme.TEXT_PRIMARY};
            }}
            
            QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {{
                border: 1px solid {ParaViewTheme.BORDER_FOCUS};
                background-color: {ParaViewTheme.BG_DARK};
            }}
            
            QLineEdit:disabled, QSpinBox:disabled, QDoubleSpinBox:disabled {{
                background-color: {ParaViewTheme.BG_DARK};
                color: {ParaViewTheme.TEXT_DISABLED};
                border: 1px solid {ParaViewTheme.BORDER_DISABLED};
            }}
            
            /* === COMBO BOX === */
            QComboBox {{
                background-color: {ParaViewTheme.BG_DARKEST};
                border: 1px solid {ParaViewTheme.BORDER_NORMAL};
                border-radius: 2px;
                padding: 5px 8px;
                color: {ParaViewTheme.TEXT_PRIMARY};
                min-width: 80px;
            }}
            
            QComboBox:hover {{
                border: 1px solid {ParaViewTheme.BORDER_FOCUS};
            }}
            
            QComboBox:focus {{
                border: 1px solid {ParaViewTheme.BORDER_FOCUS};
                background-color: {ParaViewTheme.BG_DARK};
            }}
            
            QComboBox::drop-down {{
                subcontrol-origin: padding;
                subcontrol-position: top right;
                width: 20px;
                border-left: 1px solid {ParaViewTheme.BORDER_NORMAL};
                border-top-right-radius: 2px;
                border-bottom-right-radius: 2px;
            }}
            
            QComboBox::down-arrow {{
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 5px solid {ParaViewTheme.TEXT_SECONDARY};
                width: 0px;
                height: 0px;
            }}
            
            QComboBox QAbstractItemView {{
                background-color: {ParaViewTheme.BG_MEDIUM};
                border: 1px solid {ParaViewTheme.BORDER_NORMAL};
                selection-background-color: {ParaViewTheme.ACCENT_PRIMARY};
                selection-color: {ParaViewTheme.TEXT_HIGHLIGHT};
                outline: none;
            }}
            
            /* === CHECK BOX === */
            QCheckBox {{
                spacing: 8px;
                color: {ParaViewTheme.TEXT_PRIMARY};
            }}
            
            QCheckBox::indicator {{
                width: 16px;
                height: 16px;
                border: 1px solid {ParaViewTheme.BORDER_NORMAL};
                border-radius: 2px;
                background-color: {ParaViewTheme.BG_DARKEST};
            }}
            
            QCheckBox::indicator:hover {{
                border: 1px solid {ParaViewTheme.BORDER_FOCUS};
            }}
            
            QCheckBox::indicator:checked {{
                background-color: {ParaViewTheme.ACCENT_PRIMARY};
                border: 1px solid {ParaViewTheme.ACCENT_PRIMARY};
                image: none;
            }}
            
            QCheckBox::indicator:checked:hover {{
                background-color: {ParaViewTheme.ACCENT_HOVER};
            }}
            
            /* === DOCK WIDGETS === */
            QDockWidget {{
                titlebar-close-icon: url(close.png);
                titlebar-normal-icon: url(undock.png);
                border: 1px solid {ParaViewTheme.BORDER_NORMAL};
            }}
            
            QDockWidget::title {{
                background-color: {ParaViewTheme.BG_MEDIUM};
                padding: 8px;
                border-bottom: 1px solid {ParaViewTheme.BORDER_NORMAL};
                text-align: left;
                font-weight: 600;
                color: {ParaViewTheme.TEXT_PRIMARY};
            }}
            
            QDockWidget::close-button, QDockWidget::float-button {{
                border: none;
                background: transparent;
                padding: 2px;
            }}
            
            QDockWidget::close-button:hover, QDockWidget::float-button:hover {{
                background-color: {ParaViewTheme.BG_LIGHT};
                border-radius: 2px;
            }}
            
            /* === TAB WIDGET === */
            QTabWidget::pane {{
                border: 1px solid {ParaViewTheme.BORDER_NORMAL};
                background-color: {ParaViewTheme.BG_DARK};
                top: -1px;
            }}
            
            QTabBar::tab {{
                background-color: {ParaViewTheme.BG_DARKEST};
                border: 1px solid {ParaViewTheme.BORDER_NORMAL};
                border-bottom: none;
                border-top-left-radius: 3px;
                border-top-right-radius: 3px;
                padding: 8px 16px;
                margin-right: 2px;
                color: {ParaViewTheme.TEXT_SECONDARY};
            }}
            
            QTabBar::tab:selected {{
                background-color: {ParaViewTheme.BG_DARK};
                color: {ParaViewTheme.TEXT_PRIMARY};
                border-top: 2px solid {ParaViewTheme.ACCENT_PRIMARY};
                font-weight: 600;
            }}
            
            QTabBar::tab:hover:!selected {{
                background-color: {ParaViewTheme.BG_MEDIUM};
                color: {ParaViewTheme.TEXT_PRIMARY};
            }}
            
            /* === SCROLL BARS === */
            QScrollBar:vertical {{
                border: none;
                background-color: {ParaViewTheme.BG_DARKEST};
                width: 12px;
                margin: 0;
            }}
            
            QScrollBar::handle:vertical {{
                background-color: {ParaViewTheme.BG_MEDIUM};
                min-height: 30px;
                border-radius: 6px;
                margin: 2px;
            }}
            
            QScrollBar::handle:vertical:hover {{
                background-color: {ParaViewTheme.BG_LIGHT};
            }}
            
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
            
            QScrollBar:horizontal {{
                border: none;
                background-color: {ParaViewTheme.BG_DARKEST};
                height: 12px;
                margin: 0;
            }}
            
            QScrollBar::handle:horizontal {{
                background-color: {ParaViewTheme.BG_MEDIUM};
                min-width: 30px;
                border-radius: 6px;
                margin: 2px;
            }}
            
            QScrollBar::handle:horizontal:hover {{
                background-color: {ParaViewTheme.BG_LIGHT};
            }}
            
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
                width: 0px;
            }}
            
            /* === TEXT EDIT === */
            QTextEdit, QPlainTextEdit {{
                background-color: {ParaViewTheme.BG_DARKEST};
                border: 1px solid {ParaViewTheme.BORDER_NORMAL};
                border-radius: 2px;
                color: {ParaViewTheme.TEXT_PRIMARY};
                selection-background-color: {ParaViewTheme.ACCENT_PRIMARY};
            }}
            
            QTextEdit:focus, QPlainTextEdit:focus {{
                border: 1px solid {ParaViewTheme.BORDER_FOCUS};
            }}
            
            /* === MENU BAR === */
            QMenuBar {{
                background-color: {ParaViewTheme.BG_MEDIUM};
                border-bottom: 1px solid {ParaViewTheme.BORDER_NORMAL};
                padding: 2px;
            }}
            
            QMenuBar::item {{
                background: transparent;
                padding: 6px 12px;
                border-radius: 2px;
            }}
            
            QMenuBar::item:selected {{
                background-color: {ParaViewTheme.BG_LIGHT};
            }}
            
            QMenuBar::item:pressed {{
                background-color: {ParaViewTheme.ACCENT_PRIMARY};
            }}
            
            /* === MENU === */
            QMenu {{
                background-color: {ParaViewTheme.BG_MEDIUM};
                border: 1px solid {ParaViewTheme.BORDER_NORMAL};
                padding: 4px;
            }}
            
            QMenu::item {{
                padding: 6px 24px 6px 12px;
                border-radius: 2px;
            }}
            
            QMenu::item:selected {{
                background-color: {ParaViewTheme.ACCENT_PRIMARY};
                color: {ParaViewTheme.TEXT_HIGHLIGHT};
            }}
            
            QMenu::separator {{
                height: 1px;
                background-color: {ParaViewTheme.BORDER_NORMAL};
                margin: 4px 8px;
            }}
            
            /* === STATUS BAR === */
            QStatusBar {{
                background-color: {ParaViewTheme.BG_MEDIUM};
                border-top: 1px solid {ParaViewTheme.BORDER_NORMAL};
                color: {ParaViewTheme.TEXT_PRIMARY};
            }}
            
            /* === LABELS === */
            QLabel {{
                background: transparent;
                color: {ParaViewTheme.TEXT_PRIMARY};
            }}
            
            QLabel[heading="true"] {{
                font-size: 11pt;
                font-weight: 600;
                color: {ParaViewTheme.TEXT_PRIMARY};
            }}
            
            QLabel[secondary="true"] {{
                color: {ParaViewTheme.TEXT_SECONDARY};
            }}
            
            /* === PROGRESS BAR === */
            QProgressBar {{
                border: 1px solid {ParaViewTheme.BORDER_NORMAL};
                border-radius: 3px;
                background-color: {ParaViewTheme.BG_DARKEST};
                text-align: center;
                color: {ParaViewTheme.TEXT_PRIMARY};
                height: 20px;
            }}
            
            QProgressBar::chunk {{
                background-color: {ParaViewTheme.ACCENT_PRIMARY};
                border-radius: 2px;
            }}
            
            /* === SPLITTER === */
            QSplitter::handle {{
                background-color: {ParaViewTheme.BORDER_NORMAL};
            }}
            
            QSplitter::handle:horizontal {{
                width: 1px;
            }}
            
            QSplitter::handle:vertical {{
                height: 1px;
            }}
            
            QSplitter::handle:hover {{
                background-color: {ParaViewTheme.ACCENT_PRIMARY};
            }}
            
            /* === SCROLL AREA === */
            QScrollArea {{
                border: none;
                background-color: {ParaViewTheme.BG_DARK};
            }}
            
            /* === GROUP BOX === */
            QGroupBox {{
                border: 1px solid {ParaViewTheme.BORDER_NORMAL};
                border-radius: 3px;
                margin-top: 12px;
                padding-top: 12px;
                font-weight: 600;
            }}
            
            QGroupBox::title {{
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: 10px;
                padding: 0 5px;
                color: {ParaViewTheme.TEXT_PRIMARY};
            }}
            
            /* === TOOLTIPS === */
            QToolTip {{
                background-color: #2d2d2d;
                border: 1px solid #4a4a4a;
                color: #e0e0e0;
                padding: 8px 12px;
                border-radius: 6px;
                font-size: 11px;
                font-weight: 500;
            }}
        """)

def apply_paraview_theme(app: QApplication):
    """Convenience function to apply ParaView theme"""
    ParaViewTheme.apply(app)
