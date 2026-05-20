"""
Configuration constants for the Hand Gesture Screen Controller.
All tunable parameters are centralized here.
"""

import pyautogui

# ---------------------------------------------------------------------------
# Screen
# ---------------------------------------------------------------------------
SCREEN_W, SCREEN_H = pyautogui.size()

# Disable PyAutoGUI fail-safe (move mouse to corner to abort)
pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0  # remove default 0.1s pause between calls

# ---------------------------------------------------------------------------
# Camera
# ---------------------------------------------------------------------------
CAMERA_INDEX = 0
CAMERA_W = 640
CAMERA_H = 480
PROCESS_W = 640          # frame width used for MediaPipe inference
PROCESS_H = 480

# ---------------------------------------------------------------------------
# MediaPipe Hands
# ---------------------------------------------------------------------------
MAX_HANDS = 2
MIN_DETECTION_CONFIDENCE = 0.6
MIN_TRACKING_CONFIDENCE = 0.6

# ---------------------------------------------------------------------------
# Gesture Recognition
# ---------------------------------------------------------------------------
# Threshold distance (normalised) for thumb-index pinch
PINCH_THRESHOLD = 0.045

# Minimum vertical velocity (normalised per frame) for scroll gesture
SCROLL_VELOCITY_THRESHOLD = 0.012

# ---------------------------------------------------------------------------
# Cursor Control
# ---------------------------------------------------------------------------
# Exponential smoothing factor (0 = full smooth / laggy, 1 = no smoothing)
SMOOTHING_FACTOR = 0.35

# Region of interest inside the camera frame (fraction) to map to full screen.
# This lets the user move in a smaller physical area.
FRAME_MARGIN = 0.12   # ignore outer 12 % on each side

# ---------------------------------------------------------------------------
# Gesture Stabilizer
# ---------------------------------------------------------------------------
# Number of consecutive identical-gesture frames required before action fires
GESTURE_HOLD_FRAMES = 4          # ~0.13 s at 30 FPS for move; longer for clicks

# Hold frames specifically for click actions (prevent accidental clicks)
CLICK_HOLD_FRAMES = 12           # ~0.4 s at 30 FPS

# Cooldown frames after a click before another click can fire
CLICK_COOLDOWN_FRAMES = 20       # ~0.67 s at 30 FPS

# Scroll amount (pixels) per scroll event
SCROLL_AMOUNT = 60

# ---------------------------------------------------------------------------
# Display
# ---------------------------------------------------------------------------
# Colours (BGR)
COLOR_BBOX = (0, 255, 128)
COLOR_LANDMARK = (255, 180, 0)
COLOR_LINE = (200, 200, 200)
COLOR_TEXT_BG = (30, 30, 30)
COLOR_TEXT = (0, 255, 255)
COLOR_FPS = (0, 255, 0)
COLOR_PAUSED = (0, 0, 255)

FONT_SCALE = 0.65
FONT_THICKNESS = 2
