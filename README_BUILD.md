# Weighbridge System - Executable Build Guide

## Quick Start

### To Build the Executable:

1. **Open Command Prompt** in the project folder
2. **Run the build script**:
   ```batch
   build_exe.bat
   ```
   
   OR manually:
   ```batch
   pip install pyinstaller
   pyinstaller --clean --noconfirm build.spec
   ```

3. **Find your executable**:
   - Location: `dist\WeighbridgeSystem.exe`
   - Size: ~100-150 MB

### To Run the Executable:

1. Navigate to the `dist` folder
2. Double-click `WeighbridgeSystem.exe`
3. The application will start!

## What Gets Created

When you run the executable:
- **Database**: `weighbridge.db` (created in same folder as .exe)
- **Tickets Folder**: `tickets\` (PDF tickets saved here)
- **Temp Folder**: `temp_tickets\` (temporary PDF files)

## Default Login Credentials

- **Admin**:
  - Username: `admin`
  - Password: `admin`

- **Operator**:
  - Username: `user`
  - Password: `user`

## Distribution

### Single File Distribution (Recommended)
- Copy only `WeighbridgeSystem.exe` to any Windows computer
- No installation needed - just double-click to run
- Database and folders are created automatically

### Complete Package
- Copy the entire `dist` folder
- Users can run the .exe from anywhere

## System Requirements

- **OS**: Windows 10/11 (64-bit)
- **RAM**: 4 GB minimum
- **Disk Space**: 200 MB for the executable
- **No Python Required**: Everything is bundled!

## Troubleshooting

### "Windows protected your PC" Warning
- Click "More info" → "Run anyway"
- This is normal for unsigned executables

### Antivirus Flags the File
- Add an exception in your antivirus
- PyInstaller executables sometimes trigger false positives

### Application Won't Start
- Check if you have Windows 10/11
- Try running from Command Prompt to see error messages
- Make sure the folder is writable (for database creation)

### Missing Features
- Ensure you're using the latest build
- Check that all dependencies were included in the build

## Building from Source

If you need to rebuild:

1. Install dependencies:
   ```batch
   pip install -r requirements.txt
   ```

2. Run build script:
   ```batch
   build_exe.bat
   ```

## Technical Details

- **Build Tool**: PyInstaller
- **Python Version**: 3.10+
- **Framework**: PyQt6
- **Database**: SQLite (embedded)
- **Output Format**: Single-file executable

## Support

For issues or questions:
1. Check `BUILD_INSTRUCTIONS.md` for detailed build info
2. Review error messages in console
3. Ensure all dependencies are installed before building

