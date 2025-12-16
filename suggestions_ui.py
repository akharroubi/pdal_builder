"""
UI Components for Smart Pipeline Suggestions
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                                QPushButton, QFrame, QScrollArea, QSizePolicy)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QFont

try:
    import qtawesome as qta
    HAS_QTAWESOME = True
except ImportError:
    HAS_QTAWESOME = False

from smart_suggestions import Suggestion, get_suggestion_color


class SuggestionCard(QFrame):
    """Card widget for displaying a single suggestion."""
    
    clicked = Signal(str)  # Emits node_type
    
    def __init__(self, suggestion: Suggestion, parent=None):
        super().__init__(parent)
        self.suggestion = suggestion
        self.setup_ui()
    
    def setup_ui(self):
        self.setStyleSheet(f"""
            SuggestionCard {{
                background-color: #2b2b2b;
                border: 1px solid #3d3d3d;
                border-left: 3px solid {get_suggestion_color(self.suggestion.category)};
                border-radius: 4px;
                padding: 8px;
            }}
            SuggestionCard:hover {{
                background-color: #333;
                border-color: #555;
            }}
            QLabel {{
                background: transparent;
                color: #e0e0e0;
            }}
            QPushButton {{
                background-color: #3b82f6;
                color: white;
                border: none;
                padding: 4px 12px;
                border-radius: 3px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #2563eb;
            }}
        """)
        
        self.setCursor(Qt.PointingHandCursor)
        self.setFrameShape(QFrame.StyledPanel)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(4)
        
        # Header with priority and confidence
        header_layout = QHBoxLayout()
        
        # Priority badge
        priority_icons = ['🔥', '💡', 'ℹ️']
        priority_label = QLabel(priority_icons[self.suggestion.priority - 1])
        priority_label.setStyleSheet("font-size: 16px;")
        header_layout.addWidget(priority_label)
        
        # Node type
        node_label = QLabel(self.suggestion.node_type)
        node_font = QFont()
        node_font.setBold(True)
        node_font.setPointSize(10)
        node_label.setFont(node_font)
        header_layout.addWidget(node_label)
        
        header_layout.addStretch()
        
        # Confidence stars
        confidence_stars = '⭐' * int(self.suggestion.confidence * 5)
        confidence_label = QLabel(confidence_stars)
        header_layout.addWidget(confidence_label)
        
        layout.addLayout(header_layout)
        
        # Reason
        reason_label = QLabel(self.suggestion.reason)
        reason_label.setStyleSheet("color: #b0b0b0; font-size: 9pt;")
        reason_label.setWordWrap(True)
        layout.addWidget(reason_label)
        
        # Add button
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        add_btn = QPushButton("Add to Pipeline")
        if HAS_QTAWESOME:
            add_btn.setIcon(qta.icon('fa5s.plus', color='white'))
        add_btn.clicked.connect(lambda: self.clicked.emit(self.suggestion.node_type))
        btn_layout.addWidget(add_btn)
        
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)


class SuggestionsPanel(QWidget):
    """Panel showing smart suggestions for pipeline construction."""
    
    node_requested = Signal(str)  # Emits node_type to add
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header
        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background-color: #2b2b2b;
                border-bottom: 1px solid #3d3d3d;
            }
            QLabel {
                color: #e0e0e0;
                font-weight: bold;
                padding: 8px;
            }
        """)
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(8, 8, 8, 8)
        
        title = QLabel("💡 Smart Suggestions")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(10)
        title.setFont(title_font)
        header_layout.addWidget(title)
        
        header.setLayout(header_layout)
        layout.addWidget(header)
        
        # Scroll area for suggestions
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #1e1e1e;
            }
        """)
        
        self.suggestions_container = QWidget()
        self.suggestions_layout = QVBoxLayout()
        self.suggestions_layout.setSpacing(8)
        self.suggestions_layout.setContentsMargins(8, 8, 8, 8)
        self.suggestions_container.setLayout(self.suggestions_layout)
        
        scroll.setWidget(self.suggestions_container)
        layout.addWidget(scroll)
        
        self.setLayout(layout)
        
        # Show initial message
        self.show_message("Select a node to see suggestions")
    
    def update_suggestions(self, suggestions: list):
        """Update displayed suggestions."""
        # Clear existing
        while self.suggestions_layout.count():
            item = self.suggestions_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        if not suggestions:
            self.show_message("No suggestions available")
            return
        
        # Add new suggestions
        for suggestion in suggestions:
            card = SuggestionCard(suggestion)
            card.clicked.connect(self.node_requested.emit)
            self.suggestions_layout.addWidget(card)
        
        self.suggestions_layout.addStretch()
    
    def show_message(self, message: str):
        """Show a message when no suggestions available."""
        while self.suggestions_layout.count():
            item = self.suggestions_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        label = QLabel(message)
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("""
            QLabel {
                color: #888;
                font-style: italic;
                padding: 20px;
            }
        """)
        self.suggestions_layout.addWidget(label)
        self.suggestions_layout.addStretch()


class PipelineRecommendationsWidget(QFrame):
    """Widget showing overall pipeline recommendations."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        self.setStyleSheet("""
            QFrame {
                background-color: #2b2b2b;
                border: 1px solid #3d3d3d;
                border-radius: 4px;
            }
            QLabel {
                color: #e0e0e0;
                padding: 4px;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(4)
        
        # Title
        title = QLabel("📊 Pipeline Analysis")
        title_font = QFont()
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Recommendations container
        self.recommendations_layout = QVBoxLayout()
        self.recommendations_layout.setSpacing(2)
        layout.addLayout(self.recommendations_layout)
        
        self.setLayout(layout)
        
        # Show initial message
        self.show_message("Build your pipeline to see analysis")
    
    def update_recommendations(self, recommendations: list):
        """Update displayed recommendations."""
        # Clear existing
        while self.recommendations_layout.count():
            item = self.recommendations_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        if not recommendations:
            self.show_message("Pipeline looks good! ✓")
            return
        
        # Add recommendations
        for rec in recommendations:
            label = QLabel(rec)
            label.setWordWrap(True)
            label.setStyleSheet("color: #e0e0e0; font-size: 9pt; padding: 2px;")
            self.recommendations_layout.addWidget(label)
    
    def show_message(self, message: str):
        """Show a message."""
        while self.recommendations_layout.count():
            item = self.recommendations_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        label = QLabel(message)
        label.setStyleSheet("color: #888; font-style: italic;")
        self.recommendations_layout.addWidget(label)
