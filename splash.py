"""
Modern Splash Screen for PDAL Pipeline Builder
"""
from PySide6.QtWidgets import QSplashScreen, QLabel, QVBoxLayout, QWidget, QProgressBar
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, Signal, QThread
from PySide6.QtGui import QPixmap, QPainter, QColor, QFont, QLinearGradient, QPen
import time


class LoadingWorker(QThread):
    """Background worker to simulate loading tasks"""
    progress = Signal(int, str)
    finished = Signal()
    
    def __init__(self):
        super().__init__()
        self.tasks = [
            (30, "Initializing..."),
            (70, "Loading components..."),
            (100, "Ready!")
        ]
    
    def run(self):
        for progress, message in self.tasks:
            time.sleep(0.08)  # Much faster
            self.progress.emit(progress, message)
        self.finished.emit()


class ModernSplashScreen(QSplashScreen):
    """Modern animated splash screen with gradient background"""
    
    def __init__(self):
        # Create a transparent pixmap
        pixmap = QPixmap(700, 450)
        pixmap.fill(Qt.transparent)
        super().__init__(pixmap)
        
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint | Qt.SplashScreen)
        
        # Setup UI
        self.setup_ui()
        
        # Start loading worker
        self.worker = LoadingWorker()
        self.worker.progress.connect(self.update_progress)
        self.worker.finished.connect(self.on_loading_finished)
        
        # Fade in animation
        self.setWindowOpacity(0)
        self.fade_animation = QPropertyAnimation(self, b"windowOpacity")
        self.fade_animation.setDuration(500)
        self.fade_animation.setStartValue(0)
        self.fade_animation.setEndValue(1)
        self.fade_animation.setEasingCurve(QEasingCurve.InOutQuad)
        self.fade_animation.start()
        
    def setup_ui(self):
        """Setup splash screen UI elements"""
        # Main container
        container = QWidget(self)
        container.setGeometry(0, 0, 700, 450)
        container.setStyleSheet("""
            QWidget {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #2b2b2b,
                    stop:0.5 #353535,
                    stop:1 #2b2b2b
                );
                border-radius: 20px;
            }
        """)
        
        layout = QVBoxLayout(container)
        layout.setContentsMargins(50, 80, 50, 50)
        layout.setSpacing(20)
        
        # Logo/Icon (using text for now)
        logo_label = QLabel("◆")
        logo_label.setAlignment(Qt.AlignCenter)
        logo_label.setStyleSheet("""
            QLabel {
                color: #4da6ff;
                font-size: 80px;
                font-weight: bold;
                background: transparent;
            }
        """)
        layout.addWidget(logo_label)
        
        # Title
        title = QLabel("PDAL Pipeline Builder")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 32px;
                font-weight: 700;
                background: transparent;
                letter-spacing: 1px;
            }
        """)
        layout.addWidget(title)
        
        # Subtitle
        subtitle = QLabel("Visual Pipeline Editor for Point Cloud Processing")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("""
            QLabel {
                color: #94a3b8;
                font-size: 14px;
                background: transparent;
            }
        """)
        layout.addWidget(subtitle)
        
        layout.addSpacing(30)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(6)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                background-color: rgba(255, 255, 255, 0.1);
                border-radius: 3px;
                border: none;
            }
            QProgressBar::chunk {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4da6ff,
                    stop:1 #66b3ff
                );
                border-radius: 3px;
            }
        """)
        layout.addWidget(self.progress_bar)
        
        # Status label
        self.status_label = QLabel("Initializing...")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("""
            QLabel {
                color: #64748b;
                font-size: 12px;
                background: transparent;
            }
        """)
        layout.addWidget(self.status_label)
        
        layout.addSpacing(20)
        
        # Version
        version = QLabel("v1.0.0")
        version.setAlignment(Qt.AlignCenter)
        version.setStyleSheet("""
            QLabel {
                color: #475569;
                font-size: 11px;
                background: transparent;
            }
        """)
        layout.addWidget(version)
        
        layout.addStretch()
    
    def start_loading(self):
        """Start the loading process"""
        self.worker.start()
    
    def update_progress(self, value, message):
        """Update progress bar and status message"""
        self.progress_bar.setValue(value)
        self.status_label.setText(message)
    
    def on_loading_finished(self):
        """Called when loading is complete"""
        # Small delay before fade out
        QTimer.singleShot(500, self.fade_out)
    
    def fade_out(self):
        """Fade out and close splash"""
        fade_out = QPropertyAnimation(self, b"windowOpacity")
        fade_out.setDuration(400)
        fade_out.setStartValue(1)
        fade_out.setEndValue(0)
        fade_out.setEasingCurve(QEasingCurve.InOutQuad)
        fade_out.finished.connect(self.close)
        fade_out.start()
    
    def drawContents(self, painter):
        """Override to add custom painting if needed"""
        super().drawContents(painter)
