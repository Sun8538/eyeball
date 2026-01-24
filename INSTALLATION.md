# 🚀 Complete Installation Guide - Smart Eye Control

**Step-by-step guide to install and run Smart Eye Control on a new laptop**

---

## 📑 Table of Contents

1. [Quick Start (3 Minutes)](#quick-start)
2. [Detailed Installation](#detailed-installation)
3. [PyAudio Installation (Optional)](#pyaudio-installation-optional)
4. [Troubleshooting](#troubleshooting)
5. [Verification](#verification)

---

## ⚡ Quick Start

### For Users Who Want to Skip Voice Control:

```powershell
# 1. Copy the entire Eyeball folder to your new laptop

# 2. Open PowerShell in the Eyeball folder and run:
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt

# 3. Run the application:
python smart_eye_control.py
```

**That's it!** The app will run with:
- ✅ Eye tracking
- ✅ Blink clicking
- ✅ Keyboard shortcuts
- ⚠️ Voice control disabled (optional feature)

---

## 📦 Detailed Installation

### Step 1: System Prerequisites

#### Check Python Installation:

```powershell
# Open PowerShell and check Python version
python --version
```

**Expected output:** `Python 3.8.0` or higher

If Python is not installed:
1. Download from: https://www.python.org/downloads/
2. **IMPORTANT:** Check "Add Python to PATH" during installation
3. Restart PowerShell after installation

#### Check pip:

```powershell
pip --version
```

If pip is not found, install it:
```powershell
python -m ensurepip --upgrade
```

---

### Step 2: Copy Project Files

**Copy these folders/files to your new laptop:**

```
Eyeball/
├── smart_eye_control.py      ✅ REQUIRED
├── config.py                 ✅ REQUIRED
├── voice_control.py          ✅ REQUIRED
├── utils.py                  ✅ REQUIRED
├── requirements.txt          ✅ REQUIRED
├── model/                    ✅ REQUIRED (entire folder)
│   └── shape_predictor_68_face_landmarks.dat
├── README.md                 📄 Recommended
├── USER_GUIDE.md            📄 Recommended
├── INSTALLATION.md          📄 This file
└── (other .md files)        📄 Optional

DO NOT COPY:
❌ .venv/
❌ __pycache__/
❌ *.pyc
```

**Transfer Method Options:**
- USB drive
- Cloud storage (OneDrive, Google Drive, Dropbox)
- Network share
- GitHub/Git repository

---

### Step 3: Create Virtual Environment

Open PowerShell in the `Eyeball` folder:

```powershell
# Navigate to the project folder
cd C:\path\to\Eyeball

# Create virtual environment
python -m venv .venv

# Activate it
.venv\Scripts\Activate.ps1
```

**If you see an execution policy error:**

```powershell
# Run this first (requires Administrator):
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then activate again:
.venv\Scripts\Activate.ps1
```

**Successful activation looks like:**
```
(.venv) PS C:\path\to\Eyeball>
```

---

### Step 4: Install Core Dependencies

With the virtual environment activated:

```powershell
# Upgrade pip first
pip install --upgrade pip

# Install all required packages (excluding PyAudio)
pip install opencv-python numpy imutils dlib-bin pyautogui pynput SpeechRecognition
```

**Expected output:**
```
Successfully installed opencv-python-4.x.x numpy-2.x.x imutils-0.5.4 
dlib-bin-19.x.x pyautogui-0.9.x pynput-1.7.x SpeechRecognition-3.x.x
```

**Installation time:** 2-5 minutes (depending on internet speed)

---

### Step 5: Verify Installation

```powershell
# Check installed packages
pip list

# You should see all the packages listed
```

Run a quick test:

```powershell
python -c "import cv2, numpy, dlib, pyautogui, pynput; print('✅ All core packages imported successfully!')"
```

---

### Step 6: Run the Application

```powershell
python smart_eye_control.py
```

**Expected output:**
```
Loading facial landmark model...
Screen resolution: 1920x1080
⚠️ Microphone initialization failed: Could not find PyAudio; check installation
Voice control disabled. Using keyboard only.
Initializing camera...
   Trying DirectShow backend for better Windows compatibility...
   Testing camera...
✅ Camera initialized successfully!

======================================================================
SMART EYE CONTROL - BLINK CLICKING MODE
======================================================================
...
```

**This is NORMAL!** The app works perfectly without PyAudio.

---

## 🎤 PyAudio Installation (Optional)

**⚠️ WARNING:** PyAudio is tricky to install and requires C++ build tools. **The application works perfectly without it!** Only follow these steps if you specifically want voice control.

### Option 1: Pre-built Wheel (Easiest)

```powershell
# Try installing pre-built wheel from unofficial repository
pip install pipwin
pipwin install pyaudio
```

If this works, great! If not, try Option 2.

### Option 2: Microsoft C++ Build Tools

**Required for PyAudio compilation:**

1. **Download Microsoft C++ Build Tools:**
   - Visit: https://visualstudio.microsoft.com/visual-cpp-build-tools/
   - Download "Build Tools for Visual Studio 2022"
   - Size: ~6 GB download, ~10 GB installed

2. **Install with these workloads:**
   - ✅ Desktop development with C++
   - ✅ MSVC v143 - VS 2022 C++ x64/x86 build tools
   - ✅ Windows 10/11 SDK

3. **Restart your computer**

4. **Install PyAudio:**
   ```powershell
   pip install pyaudio
   ```

### Option 3: Use Pre-compiled Wheel Directly

```powershell
# For Python 3.11 (64-bit Windows):
pip install https://github.com/intxcc/pyaudio_portaudio/releases/download/v19.7.0/PyAudio-0.2.13-cp311-cp311-win_amd64.whl

# For Python 3.12 (64-bit Windows):
pip install https://github.com/intxcc/pyaudio_portaudio/releases/download/v19.7.0/PyAudio-0.2.13-cp312-cp312-win_amd64.whl
```

**Note:** Adjust the URL based on your Python version. Check with `python --version`.

### Verify PyAudio Installation:

```powershell
python -c "import pyaudio; print('✅ PyAudio installed successfully!')"
```

---

## 🔧 Troubleshooting

### Problem 1: "Python is not recognized"

**Cause:** Python not in PATH

**Solution:**
1. Reinstall Python with "Add to PATH" checked
2. Or manually add Python to PATH:
   - Search "Environment Variables" in Windows
   - Edit PATH variable
   - Add: `C:\Users\YourName\AppData\Local\Programs\Python\Python3xx`

### Problem 2: "Cannot open camera"

**Causes & Solutions:**

1. **Camera in use by another app:**
   - Close Zoom, Teams, Skype, Camera app
   - Open Task Manager, end any camera-related processes

2. **Camera permissions:**
   - Settings → Privacy → Camera
   - Enable "Allow apps to access your camera"

3. **Multiple cameras:**
   - Edit `config.py`
   - Try `CAMERA_ID = 1` or `CAMERA_ID = 2`

4. **Run diagnostics:**
   ```powershell
   python fix_camera.py
   ```

### Problem 3: "ModuleNotFoundError"

**Cause:** Package not installed or virtual environment not activated

**Solution:**
```powershell
# Make sure virtual environment is activated
.venv\Scripts\Activate.ps1

# Reinstall packages
pip install -r requirements.txt
```

### Problem 4: "dlib not found" or "shape_predictor error"

**Cause:** Missing model file

**Solution:**
1. Ensure `model/` folder exists in project directory
2. Verify `shape_predictor_68_face_landmarks.dat` is inside
3. File should be ~95 MB

If missing, download from:
```
http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2
```

Extract and place in `model/` folder.

### Problem 5: Execution Policy Error (PowerShell)

**Error:**
```
.venv\Scripts\Activate.ps1 cannot be loaded because running scripts is disabled
```

**Solution:**
```powershell
# Run as Administrator:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Or use bypass for single session:
powershell -ExecutionPolicy Bypass
```

### Problem 6: PyAudio Installation Fails

**This is NORMAL and EXPECTED!**

**Solution:** Just skip PyAudio! The app works great without it.

**Features without PyAudio:**
- ✅ Eye tracking
- ✅ Blink clicking
- ✅ All keyboard shortcuts
- ✅ Drag and selection
- ❌ Voice commands (not critical)

---

## ✅ Verification Checklist

Before running the application:

```
✅ Python 3.8+ installed
✅ pip working
✅ Virtual environment created and activated
✅ Core packages installed (opencv-python, numpy, dlib-bin, etc.)
✅ model/ folder with shape_predictor file exists
✅ Camera permissions enabled
✅ No other apps using the camera
```

---

## 🎯 Quick Test Script

Create a file `test_installation.py`:

```python
"""Quick installation verification"""
import sys

print("Testing Smart Eye Control dependencies...\n")

# Test imports
tests = {
    'opencv-python': 'cv2',
    'numpy': 'numpy',
    'dlib': 'dlib',
    'imutils': 'imutils',
    'pyautogui': 'pyautogui',
    'pynput': 'pynput',
    'SpeechRecognition': 'speech_recognition',
}

failed = []
for package, module in tests.items():
    try:
        __import__(module)
        print(f"✅ {package:20s} - OK")
    except ImportError as e:
        print(f"❌ {package:20s} - FAILED: {e}")
        failed.append(package)

# Test PyAudio separately (optional)
try:
    import pyaudio
    print(f"✅ {'pyaudio (optional)':20s} - OK")
except ImportError:
    print(f"⚠️  {'pyaudio (optional)':20s} - Not installed (voice control disabled)")

# Test model file
import os
model_path = "model/shape_predictor_68_face_landmarks.dat"
if os.path.exists(model_path):
    size_mb = os.path.getsize(model_path) / (1024 * 1024)
    print(f"✅ {'Model file':20s} - OK ({size_mb:.1f} MB)")
else:
    print(f"❌ {'Model file':20s} - NOT FOUND")
    failed.append('model file')

print("\n" + "="*60)
if not failed:
    print("✅ ALL TESTS PASSED! Ready to run smart_eye_control.py")
else:
    print(f"❌ {len(failed)} test(s) failed: {', '.join(failed)}")
    print("Please install missing dependencies.")
print("="*60)
```

Run it:
```powershell
python test_installation.py
```

---

## 🚀 First Run Commands

```powershell
# 1. Navigate to project folder
cd C:\path\to\Eyeball

# 2. Activate virtual environment
.venv\Scripts\Activate.ps1

# 3. Run the application
python smart_eye_control.py

# 4. To exit: Press 'q' or ESC, or say "stop" (if voice enabled)
```

---

## 📝 What to Expect on First Run

1. **Loading messages** (3-5 seconds)
2. **Camera initialization** (2-3 seconds)
3. **Instructions display** (help screen)
4. **Video window opens** showing your face with eye tracking overlays

**Normal warning:**
```
⚠️ Microphone initialization failed: Could not find PyAudio
Voice control disabled. Using keyboard only.
```

This means everything is working! Voice is optional.

---

## 💡 Tips for Successful Transfer

1. **Zip the project folder** before transferring to preserve structure
2. **Don't copy .venv** - recreate it on new machine
3. **Check model file integrity** - should be 95 MB
4. **Test on old laptop first** to ensure nothing breaks
5. **Document any custom changes** you made to config.py

---

## 🔗 Additional Resources

- **Main Documentation:** README.md
- **User Guide:** USER_GUIDE.md
- **Quick Reference:** QUICK_START.md
- **Camera Issues:** Run `fix_camera.py`
- **Test Features:** Run `test_features.py`

---

## 📞 Need Help?

If you encounter issues:

1. Check [Troubleshooting](#troubleshooting) section above
2. Run: `python test_system.py` for diagnostics
3. Check camera: `python fix_camera.py`
4. Verify: `python test_installation.py` (create from script above)

---

## ✨ Success Indicators

**You're ready when you see:**

```
✅ Camera initialized successfully!
✅ Global keyboard shortcuts enabled!
👁️  Eye tracking active! Look at the camera.
```

**And a video window shows:**
- Your face detected
- Green outlines around eyes
- Cursor responds to head/eye movement

---

**Happy Eye Tracking! 👁️✨**
