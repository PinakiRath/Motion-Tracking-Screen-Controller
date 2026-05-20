"""
Hand detection module using MediaPipe Tasks Vision API (v0.10.14+).
Wraps HandLandmarker to provide a clean interface returning landmarks and bounding boxes.
"""

import os
import time
from dataclasses import dataclass, field
from typing import List, Tuple

import cv2
import numpy as np
import mediapipe as mp

from src.config import (
    MAX_HANDS,
    MIN_DETECTION_CONFIDENCE,
    MIN_TRACKING_CONFIDENCE,
)

# Resolve model path relative to project root
_MODEL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "models",
    "hand_landmarker.task",
)


@dataclass
class HandResult:
    """Result of detecting a single hand."""
    landmarks: List[Tuple[float, float, float]]   # 21 normalised (x, y, z)
    bbox: Tuple[int, int, int, int]                 # (x, y, w, h) in pixel coords
    handedness: str                                  # "Left" or "Right"
    landmark_pixels: List[Tuple[int, int]] = field(default_factory=list)


# Canonical hand skeleton connections (21 points)
HAND_CONNECTIONS = frozenset({
    (0, 1), (1, 2), (2, 3), (3, 4),        # Thumb
    (0, 5), (5, 6), (6, 7), (7, 8),        # Index
    (0, 9), (9, 10), (10, 11), (11, 12),   # Middle  (via wrist)
    (0, 13), (13, 14), (14, 15), (15, 16), # Ring    (via wrist)
    (0, 17), (17, 18), (18, 19), (19, 20), # Pinky   (via wrist)
    (5, 9), (9, 13), (13, 17),             # Palm connections
})


class HandDetector:
    """Detects hands and returns landmarks + bounding boxes."""

    # MediaPipe landmark indices
    WRIST = 0
    THUMB_CMC, THUMB_MCP, THUMB_IP, THUMB_TIP = 1, 2, 3, 4
    INDEX_MCP, INDEX_PIP, INDEX_DIP, INDEX_TIP = 5, 6, 7, 8
    MIDDLE_MCP, MIDDLE_PIP, MIDDLE_DIP, MIDDLE_TIP = 9, 10, 11, 12
    RING_MCP, RING_PIP, RING_DIP, RING_TIP = 13, 14, 15, 16
    PINKY_MCP, PINKY_PIP, PINKY_DIP, PINKY_TIP = 17, 18, 19, 20

    # Connections for drawing the skeleton
    CONNECTIONS = HAND_CONNECTIONS

    def __init__(self):
        BaseOptions = mp.tasks.BaseOptions
        HandLandmarker = mp.tasks.vision.HandLandmarker
        HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
        VisionRunningMode = mp.tasks.vision.RunningMode

        options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=_MODEL_PATH),
            running_mode=VisionRunningMode.VIDEO,
            num_hands=MAX_HANDS,
            min_hand_detection_confidence=MIN_DETECTION_CONFIDENCE,
            min_hand_presence_confidence=MIN_DETECTION_CONFIDENCE,
            min_tracking_confidence=MIN_TRACKING_CONFIDENCE,
        )
        self._landmarker = HandLandmarker.create_from_options(options)
        self._frame_ts = 0  # monotonically increasing timestamp (ms)

    # ------------------------------------------------------------------
    def detect(self, frame: np.ndarray) -> List[HandResult]:
        """
        Detect hands in a BGR frame.

        Parameters
        ----------
        frame : np.ndarray  –  BGR image from OpenCV.

        Returns
        -------
        List[HandResult]  –  one entry per detected hand.
        """
        h, w, _ = frame.shape

        # Convert BGR → RGB and wrap in mp.Image
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        # Advance timestamp (must be monotonically increasing)
        self._frame_ts += 33  # ~30 FPS → 33 ms per frame
        result = self._landmarker.detect_for_video(mp_image, self._frame_ts)

        hands: List[HandResult] = []
        if not result.hand_landmarks:
            return hands

        for idx, hand_lm_list in enumerate(result.hand_landmarks):
            # Normalised landmarks
            landmarks = [
                (lm.x, lm.y, lm.z) for lm in hand_lm_list
            ]

            # Pixel coordinates for landmarks
            lm_px = [(int(lm.x * w), int(lm.y * h)) for lm in hand_lm_list]

            # Bounding box from landmarks
            xs = [p[0] for p in lm_px]
            ys = [p[1] for p in lm_px]
            pad = 20
            x1 = max(0, min(xs) - pad)
            y1 = max(0, min(ys) - pad)
            x2 = min(w, max(xs) + pad)
            y2 = min(h, max(ys) + pad)

            # Handedness
            label = "Unknown"
            if idx < len(result.handedness):
                categories = result.handedness[idx]
                if categories:
                    label = categories[0].category_name

            hands.append(
                HandResult(
                    landmarks=landmarks,
                    bbox=(x1, y1, x2 - x1, y2 - y1),
                    handedness=label,
                    landmark_pixels=lm_px,
                )
            )

        return hands

    # ------------------------------------------------------------------
    def close(self):
        """Release MediaPipe resources."""
        self._landmarker.close()
