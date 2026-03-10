"""
Splash Screen with Video Player
Displays a video animation when the application starts
"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QUrl
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtMultimediaWidgets import QVideoWidget
from PyQt6.QtGui import QPixmap
import os


class SplashScreen(QWidget):
    """Splash screen that plays a video on application startup"""
    
    finished = pyqtSignal()  # Signal emitted when splash screen is done
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        # Set fixed size for splash screen (adjust based on your video dimensions)
        self.setFixedSize(800, 600)
        
        self.init_ui()
        self.center_on_screen()
        
    def init_ui(self):
        """Initialize the UI components"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Video widget
        self.video_widget = QVideoWidget()
        self.video_widget.setStyleSheet("background-color: black;")
        layout.addWidget(self.video_widget)
        
        # Media player
        self.media_player = QMediaPlayer()
        self.audio_output = QAudioOutput()
        self.media_player.setAudioOutput(self.audio_output)
        self.media_player.setVideoOutput(self.video_widget)
        
        # Connect signals
        self.media_player.mediaStatusChanged.connect(self.on_media_status_changed)
        self.media_player.errorOccurred.connect(self.on_error)
        
        # Fallback: If video doesn't exist or fails, show static image
        self.fallback_label = QLabel()
        self.fallback_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.fallback_label.setStyleSheet("background-color: #2c3e50;")
        self.fallback_label.hide()
        layout.addWidget(self.fallback_label)
        
    def center_on_screen(self):
        """Center the splash screen on the screen"""
        screen = self.screen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)
        
    def show_splash(self):
        """Show the splash screen and start playing video"""
        self.show()
        
        # Try to load and play video
        video_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "splash.mp4")
        
        if os.path.exists(video_path):
            # Video exists, play it
            self.media_player.setSource(QUrl.fromLocalFile(video_path))
            self.media_player.play()
        else:
            # Video doesn't exist, show fallback image with timer
            self.show_fallback()
            
    def show_fallback(self):
        """Show fallback image if video is not available"""
        self.video_widget.hide()
        self.fallback_label.show()
        
        # Try to load logo as fallback
        logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "logo.png")
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path)
            scaled_pixmap = pixmap.scaled(400, 300, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.fallback_label.setPixmap(scaled_pixmap)
        else:
            self.fallback_label.setText("JP ELECTRONIC WEIGHBRIDGE")
            self.fallback_label.setStyleSheet("""
                background-color: #2c3e50;
                color: #3498db;
                font-size: 28px;
                font-weight: bold;
            """)
        
        # Auto-close after 3 seconds
        QTimer.singleShot(3000, self.close_splash)
        
    def on_media_status_changed(self, status):
        """Handle media status changes"""
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            # Video finished playing
            self.close_splash()
        elif status == QMediaPlayer.MediaStatus.LoadedMedia:
            # Video loaded successfully
            pass
        elif status == QMediaPlayer.MediaStatus.InvalidMedia:
            # Video failed to load
            self.show_fallback()
            
    def on_error(self, error, error_string):
        """Handle media player errors"""
        print(f"Media player error: {error_string}")
        self.show_fallback()
        
    def close_splash(self):
        """Close the splash screen and emit finished signal"""
        self.media_player.stop()
        self.close()
        self.finished.emit()
        
    def mousePressEvent(self, event):
        """Allow clicking to skip splash screen"""
        self.close_splash()
