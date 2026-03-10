import os
import sys

# Application Paths
# Handle PyInstaller bundle (executable)
if getattr(sys, 'frozen', False):
    # Running as compiled executable
    BASE_DIR = os.path.dirname(sys.executable)
    # Use same directory as exe for database and tickets (portable)
    DB_PATH = os.path.join(BASE_DIR, "weighbridge.db")
    TICKETS_DIR = os.path.join(BASE_DIR, "tickets")
    TEMP_TICKETS_DIR = os.path.join(BASE_DIR, "temp_tickets")
else:
    # Running as script
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DB_PATH = os.path.join(BASE_DIR, "weighbridge.db")
    TICKETS_DIR = os.path.join(BASE_DIR, "tickets")
    TEMP_TICKETS_DIR = os.path.join(BASE_DIR, "temp_tickets")

# Create directories if they don't exist
os.makedirs(TICKETS_DIR, exist_ok=True)
os.makedirs(TEMP_TICKETS_DIR, exist_ok=True)

ASSETS_DIR = os.path.join(BASE_DIR, "assets")

# Application Settings
APP_NAME = "Weighbridge System"
APP_VERSION = "1.0.0"
COMPANY_NAME = "My Company"

# Default Settings
DEFAULT_BAUD_RATE = 2400
DEFAULT_PORT = "COM6"
DEFAULT_PARITY = "EVEN"  # NONE, EVEN, ODD
DEFAULT_DATA_BITS = 7  # 7 or 8
DEFAULT_STOP_BITS = 1
