"""
Smart Eye Control - Comfort-Focused Eye Tracking with Voice Commands
Features:
- Dwell-time clicking (no winking!)
- Voice commands ("click", "right click", "select", "stop")
- Keyboard shortcuts (q, c, r, d, p)
- Fatigue detection and break reminders
- Precise text selection inside and outside windows
- Multi-level smoothing for precision
"""

from imutils import face_utils
from utils import *
import numpy as np
import pyautogui as pag
import imutils
import dlib
import cv2
import time
import threading
from collections import deque
from config import *
from pynput import keyboard

# Try to import voice control
try:
    from voice_control import VoiceController
    voice_available = True
except ImportError:
    print("⚠️ Voice control not available. Install: pip install SpeechRecognition pyaudio")
    voice_available = False

# Configure PyAutoGUI
pag.FAILSAFE = PYAUTOGUI_FAILSAFE
pag.PAUSE = PYAUTOGUI_PAUSE

# Colors
WHITE = (255, 255, 255)
YELLOW = (0, 255, 255)
RED = (0, 0, 255)
GREEN = (0, 255, 0)
BLUE = (255, 0, 0)
CYAN = (255, 255, 0)
MAGENTA = (255, 0, 255)
ORANGE = (0, 165, 255)

# State variables
class State:
    def __init__(self):
        self.drag_mode = False
        self.paused = False
        self.cursor_enabled = True
        self.dwell_start_time = None
        self.dwell_position = None
        self.last_action = ""
        self.last_action_time = 0
        self.voice_feedback = ""
        self.voice_feedback_time = 0
        self.break_reminder_time = time.time()
        self.session_start_time = time.time()
        self.blink_times = deque(maxlen=60)  # Track blinks for fatigue
        self.no_face_start = None
        
        # Smoothing buffer
        self.position_buffer = deque(maxlen=5)
        
        # Click cooldown to prevent conflicts
        self.last_manual_click_time = 0
        self.click_cooldown = 1.0  # seconds
        self.last_key_press = {}
        self.key_debounce = 0.3  # seconds
        
        # Blink detection for clicking
        self.blink_counter = 0
        self.last_blink_time = 0
        self.blink_sequence = []  # Track blink pattern
        self.long_blink_start = None
        self.click_mode = 'blink'  # 'blink', 'dwell', or 'voice_only'
        self.show_help = True
        
        # Enhanced selection and drag features
        self.selection_mode = 'normal'  # 'normal', 'word', 'line', 'paragraph'
        self.precision_mode = False  # Slower movement for precise selection
        self.drag_start_pos = None  # Track drag start position
        self.clipboard_buffer = []  # Store copy/paste history
        
        # Keyboard listener control
        self.keyboard_listener = None
        self.running = True

state = State()

# Global keyboard listener functions
def on_key_press(key):
    """Handle global keyboard shortcuts"""
    try:
        current_time = time.time()
        
        # Check debouncing
        key_char = None
        if hasattr(key, 'char') and key.char:
            key_char = key.char.lower()
        elif key == keyboard.Key.space:
            key_char = 'space'
        elif key == keyboard.Key.esc:
            key_char = 'esc'
        
        if not key_char:
            return
        
        # Debounce check
        if key_char in state.last_key_press:
            if current_time - state.last_key_press[key_char] < state.key_debounce:
                return
        
        state.last_key_press[key_char] = current_time
        
        # Handle different keys
        if key_char == KEY_QUIT or key_char == 'esc':
            print("\n⌨️ Global keyboard quit command (q/ESC) received. Exiting...")
            state.running = False
            return False  # Stop listener
        
        elif key_char == KEY_CLICK or key_char == 'c':
            pag.click(button='left')
            state.last_action = "GLOBAL KEY: LEFT CLICK"
            state.last_action_time = current_time
            state.last_manual_click_time = current_time
            state.dwell_start_time = None
            print("🖱️ Left click (via global shortcut)")
        
        elif key_char == KEY_RIGHT_CLICK or key_char == 'r':
            pag.click(button='right')
            state.last_action = "GLOBAL KEY: RIGHT CLICK"
            state.last_action_time = current_time
            state.last_manual_click_time = current_time
            state.dwell_start_time = None
            print("🖱️ Right click (via global shortcut)")
        
        elif key_char == 'x':
            pag.doubleClick()
            state.last_action = "GLOBAL KEY: DOUBLE CLICK"
            state.last_action_time = current_time
            state.last_manual_click_time = current_time
            print("🖱️ Double click (via global shortcut)")
        
        elif key_char == 't':
            # Triple click for paragraph selection
            pag.click(clicks=3)
            state.last_action = "GLOBAL KEY: TRIPLE CLICK"
            state.last_action_time = current_time
            state.last_manual_click_time = current_time
            print("🖱️ Triple click - paragraph select (via global shortcut)")
        
        elif key_char == KEY_DRAG_TOGGLE or key_char == 'd':
            state.drag_mode = not state.drag_mode
            state.dwell_start_time = None
            state.dwell_position = None
            state.last_manual_click_time = current_time
            if state.drag_mode:
                pag.mouseDown()
                state.drag_start_pos = pag.position()
                state.last_action = "📝 DRAG MODE ON - Move eyes to select"
                print("\n" + "="*60)
                print("📝 DRAG MODE ACTIVATED!")
                print("   • Mouse button is now held down")
                print("   • Move your eyes to select text/files")
                print("   • Press 'd' again to release and complete selection")
                print("="*60 + "\n")
            else:
                pag.mouseUp()
                state.drag_start_pos = None
                state.last_action = "✅ DRAG OFF - Selection complete"
                print("\n" + "="*60)
                print("✅ DRAG MODE DEACTIVATED!")
                print("   • Selection complete")
                print("   • Press SPACE to copy, 'v' to paste")
                print("="*60 + "\n")
            state.last_action_time = current_time
        
        elif key_char == KEY_PAUSE or key_char == 'p':
            state.paused = not state.paused
            state.last_action = f"GLOBAL KEY: {'PAUSED' if state.paused else 'RESUMED'}"
            state.last_action_time = current_time
            print(f"⏸️ {'PAUSED' if state.paused else '▶️ RESUMED'} (via global shortcut)")
        
        elif key_char == 'm':
            modes = ['blink', 'dwell', 'voice_only']
            current_idx = modes.index(state.click_mode)
            state.click_mode = modes[(current_idx + 1) % len(modes)]
            state.last_action = f"MODE: {state.click_mode.upper()}"
            state.last_action_time = current_time
            print(f"🔄 Mode switched to: {state.click_mode.upper()} (via global shortcut)")
        
        elif key_char == 'h':
            state.show_help = not state.show_help
            print(f"ℹ️ Help {'shown' if state.show_help else 'hidden'} (via global shortcut)")
        
        elif key_char == 's':
            # Toggle selection mode
            modes = ['normal', 'word', 'line', 'paragraph']
            current_idx = modes.index(state.selection_mode)
            state.selection_mode = modes[(current_idx + 1) % len(modes)]
            state.last_action = f"SELECTION: {state.selection_mode.upper()}"
            state.last_action_time = current_time
            print(f"📝 Selection mode: {state.selection_mode.upper()} (via global shortcut)")
        
        elif key_char == 'z':
            # Precision mode toggle
            state.precision_mode = not state.precision_mode
            state.last_action = f"PRECISION: {'ON' if state.precision_mode else 'OFF'}"
            state.last_action_time = current_time
            print(f"🎯 Precision mode: {'ON' if state.precision_mode else 'OFF'} (via global shortcut)")
        
        elif key_char == 'space':
            # Copy selection
            pag.hotkey('ctrl', 'c')
            state.last_action = "GLOBAL KEY: COPY"
            state.last_action_time = current_time
            print("📋 Copy (via global shortcut)")
        
        elif key_char == 'v':
            # Paste
            pag.hotkey('ctrl', 'v')
            state.last_action = "GLOBAL KEY: PASTE"
            state.last_action_time = current_time
            print("📋 Paste (via global shortcut)")
        
        elif key_char == 'u':
            # Undo
            pag.hotkey('ctrl', 'z')
            state.last_action = "GLOBAL KEY: UNDO"
            state.last_action_time = current_time
            print("↶ Undo (via global shortcut)")
        
        elif key_char == 'w':
            # Select word (double click)
            pag.doubleClick()
            state.last_action = "GLOBAL KEY: SELECT WORD"
            state.last_action_time = current_time
            print("📝 Select word (via global shortcut)")
        
        elif key_char == 'a':
            # Select all
            pag.hotkey('ctrl', 'a')
            state.last_action = "GLOBAL KEY: SELECT ALL"
            state.last_action_time = current_time
            print("📝 Select all (via global shortcut)")
        
        elif key_char == 'f':
            # Find/Search
            pag.hotkey('ctrl', 'f')
            state.last_action = "GLOBAL KEY: FIND"
            state.last_action_time = current_time
            print("🔍 Find (via global shortcut)")
        
        elif key_char == 'n':
            # New document/file
            pag.hotkey('ctrl', 'n')
            state.last_action = "GLOBAL KEY: NEW"
            state.last_action_time = current_time
            print("📄 New (via global shortcut)")
        
        elif key_char == 'o':
            # Open file
            pag.hotkey('ctrl', 'o')
            state.last_action = "GLOBAL KEY: OPEN"
            state.last_action_time = current_time
            print("📂 Open (via global shortcut)")
        
        elif key_char == 'l':
            # Select line (Home, Shift+End)
            pag.press('home')
            pag.hotkey('shift', 'end')
            state.last_action = "GLOBAL KEY: SELECT LINE"
            state.last_action_time = current_time
            print("📝 Select line (via global shortcut)")
        
        elif key_char == 'b':
            # Scroll up (page up)
            pag.press('pageup')
            state.last_action = "GLOBAL KEY: PAGE UP"
            state.last_action_time = current_time
            print("⬆️ Page up (via global shortcut)")
        
        elif key_char == 'n':
            # Scroll down (page down)
            pag.press('pagedown')
            state.last_action = "GLOBAL KEY: PAGE DOWN"
            state.last_action_time = current_time
            print("⬇️ Page down (via global shortcut)")
        
        elif key_char == 'g':
            # Toggle grid navigation helper
            state.show_help = not state.show_help
            print(f"ℹ️ Help grid {'shown' if state.show_help else 'hidden'} (via global shortcut)")
    
    except Exception as e:
        print(f"⚠️ Keyboard handler error: {e}")

def start_keyboard_listener():
    """Start global keyboard listener in background thread"""
    try:
        listener = keyboard.Listener(on_press=on_key_press)
        listener.daemon = True
        listener.start()
        state.keyboard_listener = listener
        print("✅ Global keyboard shortcuts enabled!")
        print("   Shortcuts work from ANY window (no need to focus terminal)")
        return listener
    except Exception as e:
        print(f"⚠️ Could not start global keyboard listener: {e}")
        print("   Falling back to window-focused shortcuts only")
        return None

# Initialize dlib face detector and predictor
print("Loading facial landmark model...")
shape_predictor = "model/shape_predictor_68_face_landmarks.dat"
detector = dlib.get_frontal_face_detector()
predictor = dlib.shape_predictor(shape_predictor)

# Get facial landmark indexes
(lStart, lEnd) = face_utils.FACIAL_LANDMARKS_IDXS["left_eye"]
(rStart, rEnd) = face_utils.FACIAL_LANDMARKS_IDXS["right_eye"]
(nStart, nEnd) = face_utils.FACIAL_LANDMARKS_IDXS["nose"]
(mStart, mEnd) = face_utils.FACIAL_LANDMARKS_IDXS["mouth"]

# Get screen size
screen_width, screen_height = pag.size()
print(f"Screen resolution: {screen_width}x{screen_height}")

# Initialize voice control
voice_controller = None
if VOICE_ENABLED and voice_available:
    voice_controller = VoiceController()
    if voice_controller.microphone:
        voice_controller.start_listening()

# Initialize camera with DirectShow backend (Windows fix)
print("Initializing camera...")
print("   Trying DirectShow backend for better Windows compatibility...")

# Try DirectShow backend first (more reliable on Windows)
vid = cv2.VideoCapture(CAMERA_ID, cv2.CAP_DSHOW)

if not vid.isOpened():
    print("   DirectShow failed, trying default backend...")
    vid = cv2.VideoCapture(CAMERA_ID)
    
if not vid.isOpened():
    print("❌ Error: Cannot open camera!")
    print("\n🔧 Troubleshooting:")
    print("   1. Close any apps using the camera (Zoom, Teams, Camera app, etc.)")
    print("   2. Check Windows camera permissions (Settings > Privacy > Camera)")
    print("   3. Try running: python fix_camera.py")
    print("   4. If you have multiple cameras, edit config.py and change CAMERA_ID")
    exit(1)

# Set camera properties
vid.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
vid.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)
vid.set(cv2.CAP_PROP_FPS, CAMERA_FPS)

# Test camera with retries
print("   Testing camera...")
max_retries = 3
for attempt in range(max_retries):
    ret, test_frame = vid.read()
    if ret and test_frame is not None:
        break
    if attempt < max_retries - 1:
        print(f"   Retry {attempt + 1}/{max_retries}...")
        time.sleep(0.5)

if not ret or test_frame is None:
    print("❌ Error: Cannot read from camera!")
    print("\n🔧 Troubleshooting:")
    print("   Camera opened but cannot read frames.")
    print("   This usually means another app is using the camera.")
    print("\n   Quick fixes:")
    print("   1. Close ALL apps that might use camera")
    print("   2. Close Windows Camera app")
    print("   3. Restart your computer")
    print("   4. Run: python fix_camera.py for detailed diagnostics")
    vid.release()
    exit(1)

print("✅ Camera initialized successfully!")

# Print instructions
print("\n" + "="*70)
print("SMART EYE CONTROL - BLINK CLICKING MODE")
print("="*70)
print("\n👁️  BLINK CLICKING (Default Mode):")
print("  Single quick blink        → Left click")
print("  Long blink (0.5s)         → Right click")
print("  Double blink              → Double click")
print("\n🎤 VOICE COMMANDS:")
print("  'click' or 'select'       → Left click")
print("  'right click' or 'menu'   → Right click")
print("  'double click'            → Double click")
print("  'drag' or 'select text'   → Toggle drag/selection mode")
print("  'scroll up/down'          → Scroll page")
print("  'pause' / 'resume'        → Pause/resume tracking")
print("  'stop' or 'quit'          → Exit program")
print("\n⌨️  GLOBAL KEYBOARD SHORTCUTS (Work from ANY window!):")
print(f"  '{KEY_CLICK}' or 'c'   → Manual left click")
print(f"  '{KEY_RIGHT_CLICK}' or 'r'   → Manual right click")
print(f"  'x'       → Double click")
print(f"  't'       → Triple click (paragraph select)")
print(f"  '{KEY_DRAG_TOGGLE}' or 'd'   → Toggle drag mode")
print(f"  'm'       → Switch mode (blink/dwell/voice)")
print(f"  's'       → Cycle selection mode (normal/word/line/paragraph)")
print(f"  'z'       → Toggle precision mode (slower for accuracy)")
print(f"  '{KEY_PAUSE}' or 'p'   → Pause/resume")
print(f"  'h'       → Toggle on-screen help")
print(f"  'Space'   → Copy (Ctrl+C)")
print(f"  'v'       → Paste (Ctrl+V)")
print(f"  'u'       → Undo (Ctrl+Z)")
print(f"  'w'       → Select word (double-click)")
print(f"  '{KEY_QUIT}' or ESC → Quit")
print("\n💡 MODES:")
print("  BLINK MODE    - Click by blinking (fastest!)")
print("  DWELL MODE    - Click by holding gaze 1.5s (no blinking)")
print("  VOICE ONLY    - Click via voice/keyboard only")
print("\n📝 TEXT SELECTION:")
print("  1. Press 'd' to start drag mode (mouse button held down)")
print("  2. Move your eyes to select text")
print("  3. Press 'd' again to release and complete selection")
print("  4. Press Space to copy, 'v' to paste")
print("  5. Use 's' to cycle through selection modes")
print(f"\nPress 'm' to cycle through modes (starts in BLINK mode)")
print("\n" + "="*70)
print("Starting in 2 seconds...")
print("="*70 + "\n")

time.sleep(2)

# Start global keyboard listener
start_keyboard_listener()

def smooth_cursor_position(new_pos):
    """Apply multi-stage smoothing for precise cursor control"""
    state.position_buffer.append(new_pos)
    
    if len(state.position_buffer) < 2:
        return new_pos
    
    # Multi-stage smoothing:
    # 1. Exponential weighting (recent positions matter more)
    weights = np.exp(np.linspace(-1, 0, len(state.position_buffer)))
    weights /= weights.sum()
    
    # 2. Calculate weighted average
    smoothed = np.average(state.position_buffer, axis=0, weights=weights)
    
    # 3. Additional Kalman-like filtering for precision mode
    if state.precision_mode and len(state.position_buffer) >= 3:
        # Apply stronger smoothing in precision mode
        prev_positions = np.array(list(state.position_buffer)[-3:])
        smoothed = np.mean(prev_positions, axis=0)
    
    return tuple(smoothed.astype(int))

def detect_blink_click(avgEAR, current_time):
    """Detect blink patterns for clicking with improved reliability"""
    if state.click_mode != 'blink' or state.drag_mode or state.paused:
        return None
    
    # Adjusted threshold for better detection (lower = easier to trigger)
    BLINK_THRESHOLD = 0.21  # Balanced threshold for detection
    MIN_BLINK_DURATION = 0.10  # Minimum blink time to be considered intentional
    LONG_BLINK_DURATION = 0.5  # Duration for right-click (reduced from 0.6)
    DOUBLE_BLINK_WINDOW = 0.7  # Time window to detect double blink
    
    # Single blink = Left click
    if avgEAR < BLINK_THRESHOLD:  # Eyes closed
        if state.blink_counter == 0:
            state.blink_counter = 1
            state.last_blink_time = current_time
            state.long_blink_start = current_time
    else:  # Eyes open
        if state.blink_counter == 1:
            blink_duration = current_time - state.long_blink_start
            
            # Long blink (>0.6s) = Right click
            if blink_duration > LONG_BLINK_DURATION:
                state.blink_counter = 0
                state.long_blink_start = None
                state.blink_sequence = []  # Clear sequence
                return 'right_click'
            
            # Quick blink = Left click (or double click)
            elif blink_duration > MIN_BLINK_DURATION:
                # Check for double blink
                if state.blink_sequence and (current_time - state.blink_sequence[-1]) < DOUBLE_BLINK_WINDOW:
                    state.blink_sequence = []
                    state.blink_counter = 0
                    return 'double_click'
                else:
                    # Record this blink for potential double-click
                    state.blink_sequence.append(current_time)
                    # Clean old blinks from sequence
                    state.blink_sequence = [t for t in state.blink_sequence 
                                           if current_time - t < DOUBLE_BLINK_WINDOW]
                    state.blink_counter = 0
                    return 'left_click'
        
        state.blink_counter = 0
        state.long_blink_start = None
    
    return None

def check_dwell_click(nose_point):
    """Check if user has dwelled on position long enough to click"""
    if state.click_mode != 'dwell' or not DWELL_ENABLED or state.drag_mode or state.paused:
        state.dwell_start_time = None
        state.dwell_position = None
        return False
    
    # Prevent dwell-click if manual command was recently used
    if time.time() - state.last_manual_click_time < state.click_cooldown:
        state.dwell_start_time = None
        state.dwell_position = None
        return False
    
    # Check if cursor position is stable
    if state.dwell_position is None:
        state.dwell_position = nose_point
        state.dwell_start_time = time.time()
        return False
    
    # Calculate distance from dwell position
    distance = np.linalg.norm(np.array(nose_point) - np.array(state.dwell_position))
    
    # If moved too much, reset
    if distance > 30:  # pixels
        state.dwell_position = nose_point
        state.dwell_start_time = time.time()
        return False
    
    # Check if enough time has passed
    elapsed = time.time() - state.dwell_start_time
    
    if elapsed >= DWELL_TIME:
        # Dwell click!
        state.dwell_start_time = None
        state.dwell_position = None
        return True
    
    return False

def draw_dwell_progress(frame, elapsed_ratio):
    """Draw circular progress indicator for dwell-time"""
    if not SHOW_DWELL_CIRCLE or state.dwell_position is None:
        return
    
    # Draw at dwell position
    center = state.dwell_position
    radius = 40
    thickness = 5
    
    # Calculate angle for progress
    angle = int(360 * elapsed_ratio)
    
    # Draw background circle
    cv2.circle(frame, center, radius, (100, 100, 100), 2)
    
    # Draw progress arc
    cv2.ellipse(frame, center, (radius, radius), -90, 0, angle, GREEN, thickness)
    
    # Draw center dot
    cv2.circle(frame, center, 5, GREEN, -1)

def handle_voice_command(command):
    """Execute voice command"""
    state.voice_feedback = command.upper()
    state.voice_feedback_time = time.time()
    current_time = time.time()
    
    if command == 'click':
        pag.click(button='left')
        state.last_action = "VOICE: LEFT CLICK"
        state.last_action_time = current_time
        state.last_manual_click_time = current_time  # Set cooldown
        state.dwell_start_time = None  # Reset dwell
    
    elif command == 'right_click':
        pag.click(button='right')
        state.last_action = "VOICE: RIGHT CLICK"
        state.last_action_time = current_time
        state.last_manual_click_time = current_time  # Set cooldown
        state.dwell_start_time = None  # Reset dwell
    
    elif command == 'double_click':
        pag.doubleClick()
        state.last_action = "VOICE: DOUBLE CLICK"
        state.last_action_time = current_time
        state.last_manual_click_time = current_time  # Set cooldown
        state.dwell_start_time = None  # Reset dwell
    
    elif command == 'drag_toggle':
        state.drag_mode = not state.drag_mode
        state.dwell_start_time = None  # Reset dwell timer
        state.dwell_position = None
        state.last_manual_click_time = current_time  # Set cooldown
        if state.drag_mode:
            pag.mouseDown()
            state.drag_start_pos = pag.position()
            state.last_action = "VOICE: DRAG MODE ON"
            print("🎙️ Voice: Drag mode activated")
        else:
            pag.mouseUp()
            state.drag_start_pos = None
            state.last_action = "VOICE: DRAG MODE OFF"
            print("🎙️ Voice: Drag mode deactivated")
        state.last_action_time = current_time
    
    elif command == 'scroll_up':
        pag.scroll(5)  # Scrolls 5 units (approximately 4-5 lines)
        state.last_action = "VOICE: SCROLL UP"
        state.last_action_time = time.time()
    
    elif command == 'scroll_down':
        pag.scroll(-5)  # Scrolls 5 units (approximately 4-5 lines)
        state.last_action = "VOICE: SCROLL DOWN"
        state.last_action_time = time.time()
    
    elif command == 'pause':
        state.paused = True
        state.last_action = "VOICE: PAUSED"
        state.last_action_time = time.time()
        print("🎙️ Voice: System PAUSED")
    
    elif command == 'resume':
        state.paused = False
        state.last_action = "VOICE: RESUMED"
        state.last_action_time = time.time()
        print("🎙️ Voice: System RESUMED")
    
    elif command == 'stop':
        print("🎙️ Voice: Stop command received")
        state.running = False
        return True  # Signal to quit
    
    elif command == 'triple_click':
        pag.click(clicks=3)
        state.last_action = "VOICE: TRIPLE CLICK"
        state.last_action_time = current_time
        state.last_manual_click_time = current_time
        print("🎙️ Voice: Triple click - paragraph select")
    
    elif command == 'drag_on':
        if not state.drag_mode:
            state.drag_mode = True
            pag.mouseDown()
            state.drag_start_pos = pag.position()
            state.last_action = "VOICE: DRAG START"
            print("🎙️ Voice: Drag started")
            state.last_action_time = current_time
    
    elif command == 'drag_off':
        if state.drag_mode:
            state.drag_mode = False
            pag.mouseUp()
            state.drag_start_pos = None
            state.last_action = "VOICE: DRAG END"
            print("🎙️ Voice: Drag ended")
            state.last_action_time = current_time
    
    elif command == 'select_word':
        pag.doubleClick()
        state.last_action = "VOICE: SELECT WORD"
        state.last_action_time = current_time
        print("🎙️ Voice: Word selected")
    
    elif command == 'select_line':
        # Triple click then Shift+End for line selection
        pag.tripleClick()
        state.last_action = "VOICE: SELECT LINE"
        state.last_action_time = current_time
        print("🎙️ Voice: Line selected")
    
    elif command == 'copy':
        pag.hotkey('ctrl', 'c')
        state.last_action = "VOICE: COPY"
        state.last_action_time = current_time
        print("🎙️ Voice: Copied to clipboard")
    
    elif command == 'paste':
        pag.hotkey('ctrl', 'v')
        state.last_action = "VOICE: PASTE"
        state.last_action_time = current_time
        print("🎙️ Voice: Pasted from clipboard")
    
    elif command == 'cut':
        pag.hotkey('ctrl', 'x')
        state.last_action = "VOICE: CUT"
        state.last_action_time = current_time
        print("🎙️ Voice: Cut to clipboard")
    
    elif command == 'undo':
        pag.hotkey('ctrl', 'z')
        state.last_action = "VOICE: UNDO"
        state.last_action_time = current_time
        print("🎙️ Voice: Undo")
    
    elif command == 'redo':
        pag.hotkey('ctrl', 'y')
        state.last_action = "VOICE: REDO"
        state.last_action_time = current_time
        print("🎙️ Voice: Redo")
    
    elif command == 'select_all':
        pag.hotkey('ctrl', 'a')
        state.last_action = "VOICE: SELECT ALL"
        state.last_action_time = current_time
        print("🎙️ Voice: Selected all")
    
    elif command == 'precision_toggle':
        state.precision_mode = not state.precision_mode
        state.last_action = f"VOICE: PRECISION {'ON' if state.precision_mode else 'OFF'}"
        state.last_action_time = current_time
        print(f"🎙️ Voice: Precision mode {'ON' if state.precision_mode else 'OFF'}")
    
    return False

def check_fatigue():
    """Check for eye fatigue based on blink rate"""
    if not FATIGUE_DETECTION or len(state.blink_times) < 10:
        return False
    
    # Calculate blinks per minute
    time_span = state.blink_times[-1] - state.blink_times[0]
    if time_span < 10:  # Need at least 10 seconds of data
        return False
    
    blinks_per_minute = (len(state.blink_times) / time_span) * 60
    
    return blinks_per_minute < LOW_BLINK_THRESHOLD

def check_break_reminder():
    """Check if it's time for a break reminder"""
    elapsed_minutes = (time.time() - state.break_reminder_time) / 60
    
    if elapsed_minutes >= BREAK_REMINDER_MINUTES:
        state.break_reminder_time = time.time()
        return True
    
    return False

# Main loop
frame_count = 0
anchor_point = None
last_nose_point = None
frame_retry_count = 0
max_frame_retries = 10

print("👁️  Eye tracking active! Look at the camera.")

try:
    while state.running:
        ret, frame = vid.read()
        if not ret or frame is None:
            frame_retry_count += 1
            if frame_retry_count <= 3:
                print("⚠️ Cannot read frame, retrying...")
            elif frame_retry_count == max_frame_retries:
                print("\n❌ Too many frame read failures!")
                print("🔧 The camera may be in use by another application.")
                print("   Close all apps using the camera and restart this program.")
                break
            time.sleep(0.1)
            continue
        
        # Reset retry count on successful frame read
        if frame_retry_count > 0:
            frame_retry_count = 0
            print("✅ Frame reading recovered")
        
        # Check if we should exit
        if not state.running:
            break
        
        frame_count += 1
        
        # Skip frames for performance if needed
        if SKIP_FRAMES > 1 and frame_count % SKIP_FRAMES != 0:
            cv2.imshow(WINDOW_NAME, frame)
            key = cv2.waitKey(1) & 0xFF
            if key == 27 or key == ord(KEY_QUIT):
                state.running = False
                break
            continue
        
        frame = cv2.flip(frame, 1)
        frame = imutils.resize(frame, width=CAMERA_WIDTH, height=CAMERA_HEIGHT)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        current_time = time.time()
        
        # Check for voice commands
        if voice_controller:
            command = voice_controller.get_command()
            if command:
                if handle_voice_command(command):
                    print("🎤 Voice command 'stop' received. Exiting...")
                    break
        
        # Handle keyboard input (only ESC/Q since we have global shortcuts now)
        key = cv2.waitKey(1) & 0xFF
        
        if key == 27 or key == ord(KEY_QUIT):  # ESC or 'q'
            print("⌨️  Keyboard quit command received. Exiting...")
            state.running = False
            break
        
        # Detect faces
        rects = detector(gray, 0)
        
        if len(rects) == 0:
            # No face detected
            cv2.putText(frame, "NO FACE DETECTED - Please look at camera", (20, 40),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, RED, 2)
            
            # Auto-pause after timeout
            if state.no_face_start is None:
                state.no_face_start = current_time
            elif current_time - state.no_face_start > AUTO_PAUSE_SECONDS:
                if not state.paused:
                    state.paused = True
                    state.last_action = "AUTO-PAUSED (No face)"
                    state.last_action_time = current_time
            
            cv2.imshow(WINDOW_NAME, frame)
            continue
        
        state.no_face_start = None
        
        # Get facial landmarks
        rect = rects[0]
        shape = predictor(gray, rect)
        shape = face_utils.shape_to_np(shape)
        
        # Extract features
        mouth = shape[mStart:mEnd]
        leftEye = shape[lStart:lEnd]
        rightEye = shape[rStart:rEnd]
        nose = shape[nStart:nEnd]
        
        # Swap eyes (frame is flipped)
        leftEye, rightEye = rightEye, leftEye
        
        # Calculate ratios
        mar = mouth_aspect_ratio(mouth)
        leftEAR = eye_aspect_ratio(leftEye)
        rightEAR = eye_aspect_ratio(rightEye)
        avgEAR = (leftEAR + rightEAR) / 2.0
        
        nose_point = (nose[3, 0], nose[3, 1])
        
        # Draw landmarks
        if SHOW_LANDMARKS:
            mouthHull = cv2.convexHull(mouth)
            leftEyeHull = cv2.convexHull(leftEye)
            rightEyeHull = cv2.convexHull(rightEye)
            
            cv2.drawContours(frame, [mouthHull], -1, YELLOW, 1)
            cv2.drawContours(frame, [leftEyeHull], -1, CYAN, 1)
            cv2.drawContours(frame, [rightEyeHull], -1, CYAN, 1)
        
        # Detect blinks for fatigue monitoring
        if avgEAR < EYE_AR_THRESH:
            state.blink_times.append(current_time)
        
        # Blink-based clicking
        blink_action = detect_blink_click(avgEAR, current_time)
        if blink_action == 'left_click':
            pag.click(button='left')
            state.last_action = "BLINK: LEFT CLICK"
            state.last_action_time = current_time
            state.last_manual_click_time = current_time
        elif blink_action == 'right_click':
            pag.click(button='right')
            state.last_action = "BLINK: RIGHT CLICK (Long)"
            state.last_action_time = current_time
            state.last_manual_click_time = current_time
        elif blink_action == 'double_click':
            pag.doubleClick()
            state.last_action = "BLINK: DOUBLE CLICK"
            state.last_action_time = current_time
            state.last_manual_click_time = current_time
        
        # Check for fatigue
        if check_fatigue():
            cv2.putText(frame, "⚠️ LOW BLINK RATE - Take a break!", (20, 120),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, ORANGE, 2)
        
        # Check for break reminder
        if check_break_reminder():
            print("\n⏰ BREAK REMINDER: You've been using for " +
                  f"{BREAK_REMINDER_MINUTES} minutes. Rest your eyes!\n")
        
        # Cursor control (if not paused)
        if not state.paused and state.cursor_enabled:
            # Initialize anchor point
            if anchor_point is None:
                anchor_point = nose_point
            
            # Smooth cursor movement
            smoothed_nose = smooth_cursor_position(nose_point)
            
            # Calculate movement delta
            dx = (smoothed_nose[0] - anchor_point[0]) * SMOOTHING_FACTOR
            dy = (smoothed_nose[1] - anchor_point[1]) * SMOOTHING_FACTOR
            
            # Calculate movement magnitude for adaptive control
            magnitude = np.sqrt(dx**2 + dy**2)
            
            # Apply dead zone from config (prevents sliding at rest)
            dead_zone = DEAD_ZONE if 'DEAD_ZONE' in dir() else 8
            
            # Enhanced dead zone: circular instead of rectangular
            if magnitude > dead_zone:
                # Apply precision mode multiplier
                if state.precision_mode:
                    speed_multiplier = 0.25  # Very slow for precise selection
                elif state.drag_mode:
                    speed_multiplier = 0.5  # Moderate speed during drag
                else:
                    speed_multiplier = 1.0  # Normal speed
                
                # Adaptive speed: slower for small movements, faster for large
                if ADAPTIVE_SMOOTHING:
                    if magnitude < 20:
                        speed_multiplier *= 0.6  # Finer control for small movements
                    elif magnitude > 50:
                        speed_multiplier *= 1.3  # Faster for large movements
                
                move_x = int(dx * MOVEMENT_SPEED / 60 * speed_multiplier)
                move_y = int(dy * MOVEMENT_SPEED / 35 * speed_multiplier)
                
                try:
                    pag.moveRel(move_x, move_y, _pause=False)
                except:
                    pass  # Ignore if cursor hits edge
            
            # Check for dwell-time click
            if state.dwell_start_time:
                elapsed = current_time - state.dwell_start_time
                elapsed_ratio = min(elapsed / DWELL_TIME, 1.0)
                draw_dwell_progress(frame, elapsed_ratio)
            
            if check_dwell_click(nose_point):
                pag.click(button='left')
                state.last_action = "DWELL CLICK"
                state.last_action_time = current_time
        
        # Draw status banner
        if SHOW_MODE_BANNER:
            banner_y = 30
            
            if state.paused:
                cv2.putText(frame, "⏸️  PAUSED", (20, banner_y),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, RED, 2)
            elif state.drag_mode:
                drag_info = f"📝 DRAG MODE - {state.selection_mode.upper()}"
                if state.precision_mode:
                    drag_info += " [PRECISION]"
                cv2.putText(frame, drag_info, (20, banner_y),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, GREEN, 2)
            else:
                mode_display = state.click_mode.upper().replace('_', ' ')
                status_text = f"✅ ACTIVE - {mode_display} MODE"
                if state.precision_mode:
                    status_text += " [PRECISION]"
                cv2.putText(frame, status_text, (20, banner_y),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, GREEN, 2)
        
        # Show last action
        if current_time - state.last_action_time < FEEDBACK_DURATION:
            cv2.putText(frame, state.last_action, (20, 70),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, MAGENTA, 2)
        
        # Show voice feedback
        if SHOW_VOICE_FEEDBACK and current_time - state.voice_feedback_time < FEEDBACK_DURATION:
            cv2.putText(frame, f"🎤 {state.voice_feedback}", (20, 100),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, CYAN, 2)
        
        # Display on-screen help
        if state.show_help:
            help_y = 150
            help_texts = [
                "=== CONTROLS (Press 'h' to hide) ===",
                f"Mode: {state.click_mode.upper()} | Selection: {state.selection_mode.upper()}",
                f"Precision: {'ON' if state.precision_mode else 'OFF'} | Drag: {'ON' if state.drag_mode else 'OFF'}",
            ]
            
            if state.click_mode == 'blink':
                help_texts.extend([
                    "--- BLINK CLICKING ---",
                    "Single Quick Blink: Left Click",
                    "Long Blink (0.5s): Right Click",
                    "Double Blink: Double Click",
                ])
            elif state.click_mode == 'dwell':
                help_texts.extend([
                    "--- DWELL CLICKING ---",
                    "Hold Gaze 1.5s: Left Click",
                    "Voice/Keyboard: Other clicks",
                ])
            else:
                help_texts.extend([
                    "--- VOICE ONLY MODE ---",
                    "Use voice or keyboard for all clicks",
                ])
            
            help_texts.extend([
                "--- GLOBAL KEYBOARD (Works Anywhere!) ---",
                "c: Click | r: Right | x: Double | t: Triple",
                "d: Drag | s: Selection Mode | z: Precision",
                "m: Click Mode | p: Pause | h: Help",
                "Space: Copy | v: Paste | u: Undo | w: Word",
                "q/ESC: Quit",
                "--- VOICE ---",
                "'click' | 'right click' | 'drag' | 'pause' | 'stop'",
            ])
            
            for i, text in enumerate(help_texts):
                if '===' in text:
                    color = WHITE
                    thickness = 2
                elif '---' in text:
                    color = YELLOW
                    thickness = 1
                else:
                    color = GREEN
                    thickness = 1
                cv2.putText(frame, text, (10, help_y + i * 20), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, thickness)
        
        # Show debug info
        if SHOW_DEBUG_INFO:
            debug_y = frame.shape[0] - 80
            cv2.putText(frame, f"EAR: {avgEAR:.2f} | MAR: {mar:.2f}", (10, debug_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, WHITE, 1)
            
            session_time = int((current_time - state.session_start_time) / 60)
            cv2.putText(frame, f"Session: {session_time}min", (10, debug_y + 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, WHITE, 1)
            
            cv2.putText(frame, f"Press '{KEY_QUIT}' or say 'stop' to quit", (10, debug_y + 40),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, WHITE, 1)
        
        # Show frame
        cv2.imshow(WINDOW_NAME, frame)

except KeyboardInterrupt:
    print("\n⌨️  Keyboard interrupt received.")
except pag.FailSafeException:
    print("\n⚠️  PyAutoGUI Failsafe triggered!")
    print("Cursor moved to screen corner - this is a safety feature.")
    print("The program will now exit safely.")
except Exception as e:
    print(f"\n❌ Unexpected error: {e}")
    import traceback
    traceback.print_exc()

finally:
    # Cleanup
    print("\n🧹 Cleaning up...")
    
    state.running = False  # Ensure state is set to stop
    
    if state.drag_mode:
        pag.mouseUp()
    
    if state.keyboard_listener:
        try:
            state.keyboard_listener.stop()
        except:
            pass
    
    if voice_controller:
        voice_controller.stop_listening()
    
    cv2.destroyAllWindows()
    vid.release()
    
    session_minutes = int((time.time() - state.session_start_time) / 60)
    print(f"\n✅ Session ended. Duration: {session_minutes} minutes")
    print("="*70)
    print("Thank you for using Smart Eye Control!")
    print("="*70)
