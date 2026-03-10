# Video Splash Screen Instructions

## Video File Requirements

### File Location
Place your splash screen video in the `assets` folder:
```
c:\Users\Jeffrey\.vscode\projects\weighing_bridge\antigravity\assets\splash.mp4
```

### Video Specifications

**Required:**
- **File Name**: `splash.mp4` (exactly this name, all lowercase)
- **File Format**: MP4 (H.264 codec recommended)
- **Location**: `assets/splash.mp4`

**Recommended:**
- **Duration**: 3-5 seconds (short and professional)
- **Resolution**: 800x600 pixels or 1280x720 pixels (16:9 or 4:3 aspect ratio)
- **File Size**: Under 10 MB for faster loading
- **Audio**: Optional (can include sound or be silent)

### Supported Video Formats
- **Primary**: `.mp4` (H.264 video codec, AAC audio codec)
- **Alternative**: `.avi`, `.mov`, `.webm` (but MP4 is recommended)

### How It Works

1. **With Video**: If `assets/splash.mp4` exists, it will play automatically when the app starts
2. **Without Video**: If the video is missing, it will show your logo for 3 seconds instead
3. **Skip**: Users can click anywhere on the splash screen to skip it

### Creating Your Video

**Tips for a professional splash screen:**
- Keep it short (3-5 seconds)
- Include your company logo/branding
- Add a fade-in/fade-out effect
- Consider adding your company name or tagline
- Export as MP4 with H.264 codec for best compatibility

**Free tools to create splash videos:**
- **Canva** (online, easy to use)
- **DaVinci Resolve** (free, professional)
- **OpenShot** (free, open-source)
- **Adobe After Effects** (paid, professional)

### Example Video Structure
```
0:00 - Fade in from black
0:01 - Show JP Electronic Weighbridge logo
0:02 - Show company name/tagline
0:04 - Fade out to black
0:05 - End
```

### Testing

1. Place your video file at: `assets/splash.mp4`
2. Run the application: `python main.py`
3. The splash screen should play automatically
4. Click anywhere to skip

### For .exe Distribution

When you build the .exe using `build_exe.bat`, the video will be automatically included in the executable. Users will see the splash screen when they launch the .exe file.

### Fallback Behavior

If the video file is not found or fails to load:
- The app will show your logo (from `assets/logo.png`) for 3 seconds
- If the logo is also missing, it will show text: "JP ELECTRONIC WEIGHBRIDGE"
- Then it will proceed to the login screen

This ensures the app always works, even without the video file.
