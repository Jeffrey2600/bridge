import sys
from PyQt6.QtWidgets import QApplication, QDialog, QMessageBox
from PyQt6.QtCore import QTimer
from database.db_manager import DBManager
from ui.login_dialog import LoginDialog
from ui.main_window import MainWindow
from ui.splash_screen import SplashScreen
from ui.styles import apply_theme
from ui.license_activation_dialog import LicenseActivationDialog
from utils.license_manager import LicenseManager

class ApplicationManager:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)
        apply_theme(self.app)
        self.login = None
        self.splash = None
        
    def check_license(self):
        # License Validation - Check BEFORE anything else
        license_manager = LicenseManager()
        is_valid, message = license_manager.validate_license()
        
        if not is_valid:
            # Show license activation dialog
            activation_dialog = LicenseActivationDialog()
            result = activation_dialog.exec()
            
            if result == QDialog.DialogCode.Accepted:
                # License activated, validate again
                is_valid, message = license_manager.validate_license()
                if not is_valid:
                    # Still invalid after activation - show error but allow retry
                    retry = QMessageBox.question(None, "License Validation Failed", 
                                               f"{message}\n\nWould you like to try activating again?",
                                               QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                    if retry == QMessageBox.StandardButton.No:
                        sys.exit(1)
                    else:
                        # Retry activation
                        activation_dialog2 = LicenseActivationDialog()
                        if activation_dialog2.exec() != QDialog.DialogCode.Accepted:
                            QMessageBox.warning(None, "License Required", 
                                              "License activation is required to use this application.\n\n"
                                              "Application will now exit.")
                            sys.exit(1)
                        # Validate one more time
                        is_valid, message = license_manager.validate_license()
                        if not is_valid:
                            QMessageBox.critical(None, "License Validation Failed", 
                                               f"{message}\n\nApplication will now exit.")
                            sys.exit(1)
            else:
                # User cancelled activation
                QMessageBox.warning(None, "License Required", 
                                  "License activation is required to use this application.\n\n"
                                  "Application will now exit.")
                sys.exit(1)
        
        # Check for expiration warning (non-blocking, show after splash)
        license_info = license_manager.get_license_info()
        if license_info and license_info.get('days_remaining') is not None:
            days_left = license_info.get('days_remaining')
            if days_left <= 0:
                # Show warning but allow to continue (grace period)
                # Will show again in settings
                pass
            elif days_left <= 7:
                # Show warning once (non-blocking)
                pass  # Show after splash in a timer

    def start(self):
        # Perform license check
        self.check_license()
        
        # Initialize Database
        db = DBManager()
        db.initialize_database()
        
        # Show Splash Screen
        self.splash = SplashScreen()
        self.splash.finished.connect(self.on_splash_finished)
        self.splash.show_splash()
        
        # Start the main event loop
        sys.exit(self.app.exec())

    def on_splash_finished(self):
        # Splash finished, now show login
        # We can close splash reference or it might close itself
        # splash.close() is called inside splash.close_splash()
        self.show_login()

    def show_login(self):
        self.login = LoginDialog()
        if self.login.exec() == QDialog.DialogCode.Accepted:
            user_role = self.login.user_role
            username = self.login.username
            self.show_main_window(user_role, username)
        else:
            # Login cancelled, quit app
            self.app.quit()

    def show_main_window(self, user_role, username):
        self.window = MainWindow(user_role, username)
        
        # Hook into closeEvent to handle logout
        # We save the original closeEvent to call it later
        original_close_event = self.window.closeEvent
        
        def wrapped_close_event(event):
            # Call original close event logic (which stops serial, etc.)
            original_close_event(event)
            
            # If the event was accepted (window is closing), check for logout
            if event.isAccepted():
                if self.window.logout_requested:
                    # Schedule login to show after this window closes
                    QTimer.singleShot(100, self.show_login)
                # If not logout requested, app will naturally quit if this was the last window
                # or we can force it:
                elif not self.window.logout_requested:
                    # Ensure app quits if main window is closed normally
                    self.app.quit()
        
        # Monkey patch the closeEvent
        self.window.closeEvent = wrapped_close_event
        
        self.window.show()

def main():
    manager = ApplicationManager()
    manager.start()

if __name__ == "__main__":
    main()
