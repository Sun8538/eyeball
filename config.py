"""
Configuration Settings for Smart Eye Control
Adjust these values to customize your experience
"""

# ==================== DWELL-TIME CLICKING ====================
DWELL_TIME = 1.5  # Seconds to hover before click (0.5 - 3.0)
DWELL_ENABLED = True  # Set to False to disable dwell-time clicks

# ==================== CURSOR MOVEMENT ====================
SMOOTHING_FACTOR = 0.85  # Higher = smoother (0.5 - 0.9) - INCREASED for stability
MOVEMENT_SPEED = 15  # Pixels per movement (10 - 40) - REDUCED for control
DEAD_ZONE = 8  # Minimum movement threshold (2-15) - INCREASED to prevent sliding
PRECISION_MODE = True  # Enable multi-stage smoothing

# ==================== VOICE COMMANDS ====================
VOICE_ENABLED = True  # Enable/disable voice control
VOICE_LANGUAGE = "en-US"  # Language for recognition
VOICE_TIMEOUT = 3  # Seconds to listen for command - INCREASED for better detection
VOICE_ENERGY_THRESHOLD = 300  # Adjust for mic sensitivity - LOWERED for better pickup
VOICE_PAUSE_THRESHOLD = 0.8  # Seconds of silence to consider end of phrase

# Voice Command Keywords
VOICE_COMMANDS = {
    'click': ['click', 'select', 'tap', 'press'],
    'right_click': ['right click', 'right', 'menu', 'context'],
    'double_click': ['double click', 'double', 'open'],
    'triple_click': ['triple click', 'triple', 'paragraph'],
    'drag_toggle': ['drag', 'select text', 'selection', 'highlight'],
    'drag_on': ['start drag', 'begin drag', 'start selection'],
    'drag_off': ['stop drag', 'end drag', 'finish selection'],
    'scroll_up': ['scroll up', 'page up', 'up'],
    'scroll_down': ['scroll down', 'page down', 'down'],
    'select_word': ['select word', 'word'],
    'select_line': ['select line', 'line'],
    'copy': ['copy', 'copy text'],
    'paste': ['paste', 'paste text'],
    'cut': ['cut', 'cut text'],
    'undo': ['undo', 'back'],
    'redo': ['redo', 'forward'],
    'select_all': ['select all', 'all'],
    'precision_toggle': ['precision', 'slow mode', 'accurate'],
    'pause': ['pause', 'wait', 'freeze'],
    'resume': ['resume', 'continue', 'go'],
    'stop': ['stop', 'quit', 'exit', 'close', 'end']
}

# ==================== KEYBOARD SHORTCUTS ====================
KEY_QUIT = 'q'  # Quit program
KEY_CLICK = 'c'  # Manual left click
KEY_RIGHT_CLICK = 'r'  # Manual right click
KEY_DRAG_TOGGLE = 'd'  # Toggle drag mode
KEY_PAUSE = 'p'  # Pause/resumeq
KEY_CALIBRATE = ' '  # Space for calibration

# ==================== EYE TRACKING THRESHOLDS ====================
EYE_AR_THRESH = 0.21  # Eye aspect ratio for blink detection (0.18 - 0.25)
MOUTH_AR_THRESH = 0.6  # Mouth aspect ratio for toggle (0.5 - 0.7)
BLINK_CONSECUTIVE_FRAMES = 2  # Frames for blink detection (2 - 5)

# ==================== COMFORT & FATIGUE ====================
BREAK_REMINDER_MINUTES = 10  # Remind for break every X minutes
AUTO_PAUSE_SECONDS = 5  # Auto-pause if no face for X seconds
FATIGUE_DETECTION = True  # Monitor blink rate for fatigue
LOW_BLINK_THRESHOLD = 3  # Blinks per minute (fatigue indicator)

# ==================== VISUAL FEEDBACK ====================
SHOW_DWELL_CIRCLE = True  # Show countdown circle for dwell
SHOW_CURSOR_PREVIEW = True  # Show enhanced cursor
SHOW_MODE_BANNER = True  # Show current mode (DRAG/PAUSE)
SHOW_VOICE_FEEDBACK = True  # Show recognized voice commands
FEEDBACK_DURATION = 2.0  # Seconds to show feedback

# ==================== CAMERA SETTINGS ====================
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
CAMERA_FPS = 30
CAMERA_ID = 0  # Change if using external webcam

# ==================== ADVANCED FEATURES ====================
GRID_NAVIGATION = False  # Enable 9-zone grid navigation
SNAP_TO_TARGETS = False  # Snap cursor to likely targets (buttons)
ADAPTIVE_SMOOTHING = True  # Adjust smoothing based on movement speed
DARK_MODE_FRIENDLY = True  # Optimize for low-light conditions

# ==================== DEBUG & DISPLAY ====================
SHOW_DEBUG_INFO = True  # Show EAR, MAR, and other metrics
SHOW_LANDMARKS = True  # Draw facial landmarks
WINDOW_NAME = "Smart Eye Control"

# ==================== FAILSAFE ====================
PYAUTOGUI_FAILSAFE = True  # Move mouse to corner to stop
PYAUTOGUI_PAUSE = 0.01  # Pause between PyAutoGUI actions

# ==================== PERFORMANCE ====================
SKIP_FRAMES = 1  # Process every Nth frame (1 = all frames, 2 = every other)
LOW_CPU_MODE = False  # Reduce processing for slower computers

# ==================== VOICE FEEDBACK (TEXT-TO-SPEECH) ====================
TTS_ENABLED = False  # Speak feedback (can be annoying)
TTS_RATE = 150  # Speech rate (words per minute)
TTS_VOLUME = 0.8  # Volume (0.0 - 1.0)

# ==================== SCROLL SETTINGS ====================
SCROLL_AMOUNT = 250  # Increase this value (default is usually 1-3)
