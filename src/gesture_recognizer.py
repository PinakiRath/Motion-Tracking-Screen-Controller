"""
Gesture recognition module.
Classifies hand gestures based on MediaPipe landmark positions.

Gesture mapping (revised):
  - Index finger only        → MOVE cursor
  - Thumb + index pinch      → LEFT CLICK  (only when index is the only finger up)
  - Index + middle (2 fingers) → SCROLL (move hand up/down to scroll)
  - Index + middle + ring (3 fingers) → RIGHT CLICK
  - Open palm (all 5)        → PAUSE tracking
"""

from enum import Enum, auto
from typing import List, Tuple, Optional
from collections import deque

import numpy as np

from src.config import PINCH_THRESHOLD, SCROLL_VELOCITY_THRESHOLD
from src.hand_detector import HandDetector


class Gesture(Enum):
    """Recognised gestures."""
    NONE = auto()
    MOVE = auto()          # index finger only  → move cursor
    LEFT_CLICK = auto()    # thumb + index pinch → left click
    RIGHT_CLICK = auto()   # 3 fingers up (index + middle + ring) → right click
    OPEN_PALM = auto()     # all fingers up       → pause
    SCROLL_UP = auto()     # two fingers, hand moves up
    SCROLL_DOWN = auto()   # two fingers, hand moves down
    SCROLL_READY = auto()  # two fingers held still — ready to scroll


class GestureRecognizer:
    """
    Classifies gestures from hand landmarks.

    Finger-extended heuristic
    -------------------------
    For fingers 1-4 (index → pinky): TIP.y < DIP.y  (more lenient than PIP)
    For thumb: |TIP.x - MCP.x| comparison relative to handedness.
    """

    # Tip / DIP / PIP indices for each finger
    FINGER_TIP_IDS = [
        HandDetector.THUMB_TIP,
        HandDetector.INDEX_TIP,
        HandDetector.MIDDLE_TIP,
        HandDetector.RING_TIP,
        HandDetector.PINKY_TIP,
    ]
    FINGER_DIP_IDS = [
        HandDetector.THUMB_IP,      # for thumb we use IP as proxy
        HandDetector.INDEX_DIP,
        HandDetector.MIDDLE_DIP,
        HandDetector.RING_DIP,
        HandDetector.PINKY_DIP,
    ]
    FINGER_PIP_IDS = [
        HandDetector.THUMB_IP,
        HandDetector.INDEX_PIP,
        HandDetector.MIDDLE_PIP,
        HandDetector.RING_PIP,
        HandDetector.PINKY_PIP,
    ]

    # Number of frames to accumulate for scroll delta averaging
    _SCROLL_HISTORY = 4

    def __init__(self):
        # Ring buffer of recent two-finger average Y positions
        self._scroll_y_history: deque = deque(maxlen=self._SCROLL_HISTORY)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def recognize(
        self,
        landmarks: List[Tuple[float, float, float]],
        handedness: str,
    ) -> Gesture:
        """
        Classify the current gesture from 21 normalised landmarks.
        """
        fingers = self._fingers_up(landmarks, handedness)
        thumb, index, middle, ring, pinky = fingers

        num_up = sum([index, middle, ring, pinky])  # exclude thumb for counting

        # ---- Open palm: all five up (4 fingers + thumb) ----
        if num_up >= 4 and thumb:
            self._reset_scroll()
            return Gesture.OPEN_PALM

        # ---- Three fingers (right click): index + middle + ring, pinky down ----
        if index and middle and ring and not pinky:
            self._reset_scroll()
            return Gesture.RIGHT_CLICK

        # ---- Two fingers (scroll mode): index + middle up, ring + pinky down ----
        if index and middle and not ring and not pinky:
            scroll = self._detect_scroll(landmarks)
            if scroll is not None:
                return scroll
            return Gesture.SCROLL_READY

        # ---- One finger (index only): move or pinch-click ----
        if index and not middle and not ring and not pinky:
            self._reset_scroll()

            # Check pinch ONLY in single-finger mode
            if self._is_pinching(landmarks):
                return Gesture.LEFT_CLICK

            return Gesture.MOVE

        # ---- Nothing recognised ----
        self._reset_scroll()
        return Gesture.NONE

    # ------------------------------------------------------------------
    def get_index_tip(self, landmarks: List[Tuple[float, float, float]]) -> Tuple[float, float]:
        """Return normalised (x, y) of the index fingertip."""
        lm = landmarks[HandDetector.INDEX_TIP]
        return lm[0], lm[1]

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _fingers_up(
        self,
        landmarks: List[Tuple[float, float, float]],
        handedness: str,
    ) -> List[bool]:
        """
        Return [thumb, index, middle, ring, pinky] booleans.

        Uses TIP vs DIP comparison for more lenient (accurate) detection
        instead of TIP vs PIP which is too strict and misses partially
        extended fingers.
        """
        result: List[bool] = []

        # ---- Thumb — x-axis based ----
        thumb_tip = landmarks[HandDetector.THUMB_TIP]
        thumb_mcp = landmarks[HandDetector.THUMB_MCP]
        # MediaPipe labels are mirrored: "Right" hand appears on left side of image
        if handedness == "Right":
            result.append(thumb_tip[0] < thumb_mcp[0])
        else:
            result.append(thumb_tip[0] > thumb_mcp[0])

        # ---- Fingers 1-4 — use TIP.y < DIP.y with a tolerance margin ----
        # Using DIP (joint closest to tip) instead of PIP gives more
        # reliable detection for partially extended fingers.
        MARGIN = 0.01  # normalised tolerance to help with borderline cases
        for tip_id, dip_id in zip(self.FINGER_TIP_IDS[1:], self.FINGER_DIP_IDS[1:]):
            tip_y = landmarks[tip_id][1]
            dip_y = landmarks[dip_id][1]
            result.append(tip_y < dip_y + MARGIN)

        return result

    def _is_pinching(self, landmarks: List[Tuple[float, float, float]]) -> bool:
        """Check if thumb and index fingertips are close together."""
        thumb = np.array(landmarks[HandDetector.THUMB_TIP][:2])
        index = np.array(landmarks[HandDetector.INDEX_TIP][:2])
        dist = np.linalg.norm(thumb - index)
        return dist < PINCH_THRESHOLD

    def _detect_scroll(self, landmarks: List[Tuple[float, float, float]]) -> Optional[Gesture]:
        """
        Detect scroll direction using smoothed vertical position delta.
        Compares oldest to newest entry in a small rolling buffer.
        """
        idx_y = landmarks[HandDetector.INDEX_TIP][1]
        mid_y = landmarks[HandDetector.MIDDLE_TIP][1]
        avg_y = (idx_y + mid_y) / 2.0

        self._scroll_y_history.append(avg_y)

        # Need at least 3 samples
        if len(self._scroll_y_history) < 3:
            return None

        # Smoothed delta: oldest vs newest
        oldest = self._scroll_y_history[0]
        newest = self._scroll_y_history[-1]
        delta = oldest - newest  # positive = hand moved up (y decreases)

        # Threshold: use a moderate value that is easy to trigger
        threshold = SCROLL_VELOCITY_THRESHOLD * 2.5  # ~0.03 normalised

        if delta > threshold:
            self._scroll_y_history.clear()
            return Gesture.SCROLL_UP
        elif delta < -threshold:
            self._scroll_y_history.clear()
            return Gesture.SCROLL_DOWN

        return None

    def _reset_scroll(self):
        """Reset scroll tracking state."""
        self._scroll_y_history.clear()
