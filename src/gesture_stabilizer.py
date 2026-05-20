"""
Gesture stabilizer — debounces gesture recognition to avoid jitter
and accidental actions.
"""

from typing import Optional

from src.gesture_recognizer import Gesture
from src.config import (
    GESTURE_HOLD_FRAMES,
    CLICK_HOLD_FRAMES,
    CLICK_COOLDOWN_FRAMES,
)


class GestureStabilizer:
    """
    Tracks consecutive gesture frames and only emits an action
    when the gesture has been held long enough.
    """

    def __init__(self):
        self._current: Gesture = Gesture.NONE
        self._count: int = 0
        self._click_cooldown: int = 0

    # ------------------------------------------------------------------
    def update(self, gesture: Gesture) -> tuple:
        """
        Feed a new per-frame gesture.

        Returns
        -------
        (gesture, is_stable) – the gesture and whether it is now
        considered stable / ready to act upon.
        """
        # Tick cooldown
        if self._click_cooldown > 0:
            self._click_cooldown -= 1

        # Same gesture as previous frame → increment count
        if gesture == self._current:
            self._count += 1
        else:
            self._current = gesture
            self._count = 1

        is_stable = self._check_stable(gesture)
        return gesture, is_stable

    # ------------------------------------------------------------------
    def consume_click(self):
        """
        Call after executing a click to start the cooldown timer,
        so we don't rapid-fire clicks.
        """
        self._click_cooldown = CLICK_COOLDOWN_FRAMES
        self._count = 0  # reset so next click needs full hold again

    # ------------------------------------------------------------------
    def _check_stable(self, gesture: Gesture) -> bool:
        """Determine if the gesture meets the hold-duration threshold."""
        if gesture == Gesture.NONE:
            return False

        # Click gestures need a longer hold AND cooldown must have elapsed
        if gesture in (Gesture.LEFT_CLICK, Gesture.RIGHT_CLICK):
            return (
                self._count >= CLICK_HOLD_FRAMES
                and self._click_cooldown <= 0
            )

        # Move / scroll / palm — shorter hold
        return self._count >= GESTURE_HOLD_FRAMES
