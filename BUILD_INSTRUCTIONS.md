# Building Weighbridge System as Executable

This guide will help you create a standalone `.exe` file for the Weighbridge System.

## Prerequisites

1. **Python 3.10+** installed
2. **All dependencies** installed (run `pip install -r requirements.txt`)
3. **PyInstaller** (will be installed automatically by the build script)

## Quick Build

### Windows (Recommended)

1. **Double-click** `build_exe.bat` or run it from command prompt:
   ```batch
   build_exe.bat
   ```

2. Wait for the build to complete (may take 2-5 minutes)

3. Find your executable in the `dist` folder:
   - `dist\WeighbridgeSystem.exe`

### Manual Build

If you prefer to build manually:

```batch
# Install PyInstaller
pip install pyinstaller

# Build using the spec file
pyinstaller --clean --noconfirm build.spec
```

## Build Output

After building, you'll find:
- **Executable**: `dist\WeighbridgeSystem.exe`
- **Size**: Approximately 100-150 MB (includes all dependencies)

## Distribution

### Option 1: Single Executable (Recommended)
- Copy `WeighbridgeSystem.exe` to any Windows computer
- The database and tickets will be created in the same folder as the .exe
- No installation required - just double-click to run!

### Option 2: Complete Package
- Copy the entire `dist` folder
- Users can run `WeighbridgeSystem.exe` from anywhere in the folder

## Important Notes

1. **Database Location**: 
   - The database (`weighbridge.db`) will be created in the same folder as the executable
   - Make sure the folder is writable

2. **Tickets Folder**:
   - PDF tickets will be saved in a `tickets` folder next to the executable
   - This folder is created automatically

3. **First Run**:
   - Default admin credentials:
     - Username: `admin`
     - Password: `admin`
   - Default operator credentials:
     - Username: `user`
     - Password: `user`

4. **Antivirus Warnings**:
   - Some antivirus software may flag PyInstaller executables
   - This is a false positive - you can safely add an exception

## Troubleshooting

### Build Fails
- Make sure all dependencies are installed: `pip install -r requirements.txt`
- Try cleaning and rebuilding: Delete `build` and `dist` folders, then rebuild

### Executable Won't Run
- Check if all required DLLs are included
- Run from command prompt to see error messages
- Make sure you're on Windows 10/11

### Missing Modules
- If you get "ModuleNotFoundError", add it to `hiddenimports` in `build.spec`

## Customization

### Application Icon
The application icon is already configured and will be automatically included when you build the .exe:
- **Icon file**: `assets/app_icon.ico`
- **Displays on**: Desktop shortcuts, taskbar, window title bars, and Windows Explorer
- **To change**: Replace `assets/app_icon.ico` with your own icon file (must be .ico format)

### Changing Executable Name
Edit `build.spec`:
```python
name='YourAppName',
```

## Support

For issues or questions, check the project documentation or contact support.

