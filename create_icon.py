"""
Script to convert the logo PNG to ICO format for Windows executable icon
"""
from PIL import Image
import os

# Path to the logo
logo_path = os.path.join("assets", "logo.png")
icon_path = os.path.join("assets", "app_icon.ico")

# Open the logo
img = Image.open(logo_path)

# ICO files support multiple sizes, we'll create common Windows icon sizes
# Windows typically uses 16x16, 32x32, 48x48, 64x64, 128x128, 256x256
icon_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]

# Save as ICO with multiple sizes
img.save(icon_path, format='ICO', sizes=icon_sizes)

print(f"✅ Icon created successfully: {icon_path}")
print("This icon will be used for:")
print("  - Desktop shortcut icon")
print("  - Taskbar icon")
print("  - Windows Explorer icon")
print("  - Application window icon")
