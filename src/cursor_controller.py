"""
Cursor controller — maps normalised fingertip coordinates to screen
coordinates and drives the OS mouse pointer.
"""

import numpy as np
import pyautogui

from src.config import (
    SCREEN_W,
    SCREEN_H,
    SMOOTHING_FACTOR,
    FRAME_MARGIN,
    SCROLL_AMOUNT,
)


class CursorController:
    """Controls the system mouse cursor with smoothed movement."""

    def __init__(self):
        self._prev_x: float = SCREEN_W / 2
        self._prev_y: float = SCREEN_H / 2

    # ------------------------------------------------------------------
    def move(self, norm_x: float, norm_y: float):
        """
        Move the cursor to the position corresponding to
        normalised (0-1) fingertip coords.

        The coords are clamped to a sub-region of the camera frame
        (excluding FRAME_MARGIN on each side) then interpolated to
        full screen resolution with exponential smoothing.
        """
        # Clamp normalised coords to the active region
        x = np.interp(
            norm_x,
            (FRAME_MARGIN, 1.0 - FRAME_MARGIN),
            (0, SCREEN_W),
        )
        y = np.interp(
            norm_y,
            (FRAME_MARGIN, 1.0 - FRAME_MARGIN),
            (0, SCREEN_H),
        )

        # Exponential smoothing
        sx = self._prev_x + SMOOTHING_FACTOR * (x - self._prev_x)
        sy = self._prev_y + SMOOTHING_FACTOR * (y - self._prev_y)

        self._prev_x = sx
        self._prev_y = sy

        # Clamp to screen bounds
        sx = max(0, min(SCREEN_W - 1, sx))
        sy = max(0, min(SCREEN_H - 1, sy))

        pyautogui.moveTo(int(sx), int(sy))

    # ------------------------------------------------------------------
    @staticmethod
    def left_click():
        """Perform a left mouse click."""
        pyautogui.click()

    @staticmethod
    def right_click():
        """Perform a right mouse click."""
        pyautogui.rightClick()

    @staticmethod
    def scroll_up(amount: int = SCROLL_AMOUNT):
        """Scroll up."""
        pyautogui.scroll(amount)

    @staticmethod
    def scroll_down(amount: int = SCROLL_AMOUNT):
        """Scroll down."""
        pyautogui.scroll(-amount)
