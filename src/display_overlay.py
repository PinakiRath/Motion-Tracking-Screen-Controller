"""
Display overlay — draws bounding boxes, landmarks, gesture labels,
and FPS counter onto the OpenCV frame.
"""

import time
from typing import List, Optional

import cv2
import numpy as np

from src.config import (
    COLOR_BBOX,
    COLOR_LANDMARK,
    COLOR_LINE,
    COLOR_TEXT,
    COLOR_TEXT_BG,
    COLOR_FPS,
    COLOR_PAUSED,
    FONT_SCALE,
    FONT_THICKNESS,
)
from src.hand_detector import HandResult, HAND_CONNECTIONS
from src.gesture_recognizer import Gesture


class DisplayOverlay:
    """Renders visual feedback on the camera frame."""

    # Hand skeleton connections
    _CONNECTIONS = list(HAND_CONNECTIONS)

    def __init__(self):
        self._prev_time = time.perf_counter()
        self._fps: float = 0.0

    # ------------------------------------------------------------------
    def draw(
        self,
        frame: np.ndarray,
        hands: List[HandResult],
        gesture: Gesture,
        is_paused: bool,
    ) -> np.ndarray:
        """
        Draw all overlays on the frame (in-place) and return it.
        """
        self._update_fps()

        for hand in hands:
            self._draw_bbox(frame, hand)
            self._draw_landmarks(frame, hand)

        self._draw_gesture_label(frame, gesture, is_paused)
        self._draw_fps(frame)
        self._draw_status(frame, is_paused, len(hands))

        return frame

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------
    def _update_fps(self):
        now = time.perf_counter()
        dt = now - self._prev_time
        self._prev_time = now
        self._fps = 1.0 / dt if dt > 0 else 0.0

    def _draw_bbox(self, frame: np.ndarray, hand: HandResult):
        x, y, w, h = hand.bbox
        cv2.rectangle(frame, (x, y), (x + w, y + h), COLOR_BBOX, 2)

        # Handedness label
        label = hand.handedness
        cv2.putText(
            frame, label, (x, y - 8),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, COLOR_BBOX, 1,
        )

    def _draw_landmarks(self, frame: np.ndarray, hand: HandResult):
        lm_px = hand.landmark_pixels

        # Draw connections
        for start_idx, end_idx in self._CONNECTIONS:
            cv2.line(frame, lm_px[start_idx], lm_px[end_idx], COLOR_LINE, 1)

        # Draw points
        for i, (px, py) in enumerate(lm_px):
            # Fingertips get larger dots
            radius = 5 if i in (4, 8, 12, 16, 20) else 3
            cv2.circle(frame, (px, py), radius, COLOR_LANDMARK, cv2.FILLED)

    def _draw_gesture_label(self, frame: np.ndarray, gesture: Gesture, is_paused: bool):
        label_map = {
            Gesture.NONE: "No gesture",
            Gesture.MOVE: "MOVE",
            Gesture.LEFT_CLICK: "LEFT CLICK",
            Gesture.RIGHT_CLICK: "RIGHT CLICK",
            Gesture.OPEN_PALM: "OPEN PALM (Paused)",
            Gesture.SCROLL_UP: "SCROLL UP",
            Gesture.SCROLL_DOWN: "SCROLL DOWN",
            Gesture.SCROLL_READY: "SCROLL READY",
        }
        text = label_map.get(gesture, "Unknown")
        color = COLOR_PAUSED if is_paused else COLOR_TEXT

        # Background rectangle for readability
        (tw, th), _ = cv2.getTextSize(
            text, cv2.FONT_HERSHEY_SIMPLEX, FONT_SCALE, FONT_THICKNESS
        )
        cv2.rectangle(frame, (10, 10), (20 + tw, 20 + th + 10), COLOR_TEXT_BG, cv2.FILLED)
        cv2.putText(
            frame, text, (15, 15 + th),
            cv2.FONT_HERSHEY_SIMPLEX, FONT_SCALE, color, FONT_THICKNESS,
        )

    def _draw_fps(self, frame: np.ndarray):
        text = f"FPS: {int(self._fps)}"
        h = frame.shape[0]
        cv2.putText(
            frame, text, (10, h - 15),
            cv2.FONT_HERSHEY_SIMPLEX, 0.6, COLOR_FPS, 2,
        )

    def _draw_status(self, frame: np.ndarray, is_paused: bool, num_hands: int):
        w = frame.shape[1]
        if num_hands == 0:
            msg = "No hand detected"
            color = (100, 100, 100)
        elif is_paused:
            msg = "PAUSED"
            color = COLOR_PAUSED
        else:
            msg = "TRACKING"
            color = COLOR_FPS

        cv2.putText(
            frame, msg, (w - 180, 30),
            cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2,
        )
