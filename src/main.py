"""
main.py — Entry point for the Hand Gesture Screen Controller.
Orchestrates webcam capture, hand detection, gesture recognition,
cursor control, and display overlay in a real-time loop.
"""

import sys
import logging
import argparse

import cv2

from src.hand_detector import HandDetector
from src.gesture_recognizer import GestureRecognizer, Gesture
from src.gesture_stabilizer import GestureStabilizer
from src.cursor_controller import CursorController
from src.display_overlay import DisplayOverlay
from src.gui_config import GUIConfig
import src.config as config


# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  [%(levelname)s]  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("gesture-ctrl")


def parse_args():
    parser = argparse.ArgumentParser(description="Hand Gesture Screen Controller")
    parser.add_argument(
        "--no-gui", action="store_true",
        help="Skip the settings GUI and use default config",
    )
    parser.add_argument(
        "--camera", type=int, default=None,
        help="Camera index (overrides GUI / config default)",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    # ---- Optional settings GUI ----
    if not args.no_gui:
        gui = GUIConfig()
        if not gui.show():
            log.info("User closed settings window — exiting.")
            return

    if args.camera is not None:
        config.CAMERA_INDEX = args.camera

    # ---- Initialise components ----
    detector = HandDetector()
    recognizer = GestureRecognizer()
    stabilizer = GestureStabilizer()
    controller = CursorController()
    overlay = DisplayOverlay()

    is_paused = False
    prev_gesture = Gesture.NONE

    # ---- Open webcam ----
    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.CAMERA_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.CAMERA_H)

    if not cap.isOpened():
        log.error("Cannot open camera %d", config.CAMERA_INDEX)
        sys.exit(1)

    log.info(
        "Camera %d opened  |  Screen %d×%d  |  Press 'q' to quit",
        config.CAMERA_INDEX, config.SCREEN_W, config.SCREEN_H,
    )

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                log.warning("Failed to grab frame — retrying…")
                continue

            # Mirror the frame so the display feels natural
            frame = cv2.flip(frame, 1)

            # Resize for processing efficiency
            proc_frame = cv2.resize(frame, (config.PROCESS_W, config.PROCESS_H))

            # ---- Detect hands ----
            hands = detector.detect(proc_frame)

            gesture = Gesture.NONE
            stable = False

            if hands:
                # Use the first (primary) hand for gesture control
                primary = hands[0]
                raw_gesture = recognizer.recognize(
                    primary.landmarks, primary.handedness
                )
                gesture, stable = stabilizer.update(raw_gesture)

                # ---- Handle gestures ----
                if gesture == Gesture.OPEN_PALM and stable:
                    if not is_paused:
                        is_paused = True
                        log.info("⏸  Tracking PAUSED (open palm)")

                elif gesture != Gesture.OPEN_PALM:
                    if is_paused:
                        is_paused = False
                        log.info("▶  Tracking RESUMED")

                    if not is_paused and stable:
                        if gesture == Gesture.MOVE:
                            tip_x, tip_y = recognizer.get_index_tip(primary.landmarks)
                            controller.move(tip_x, tip_y)

                        elif gesture == Gesture.LEFT_CLICK:
                            controller.left_click()
                            stabilizer.consume_click()
                            log.info("🖱  Left click")

                        elif gesture == Gesture.RIGHT_CLICK:
                            controller.right_click()
                            stabilizer.consume_click()
                            log.info("🖱  Right click")

                        elif gesture == Gesture.SCROLL_UP:
                            controller.scroll_up()
                            log.info("⬆  Scroll up")

                        elif gesture == Gesture.SCROLL_DOWN:
                            controller.scroll_down()
                            log.info("⬇  Scroll down")

            else:
                # No hand detected — reset stabilizer
                stabilizer.update(Gesture.NONE)

            # ---- Draw overlay on the *processing* frame ----
            overlay.draw(proc_frame, hands, gesture, is_paused)

            # ---- Show ----
            cv2.imshow("Hand Gesture Controller", proc_frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                log.info("Quit requested — shutting down.")
                break

    except KeyboardInterrupt:
        log.info("Interrupted — shutting down.")

    finally:
        cap.release()
        cv2.destroyAllWindows()
        detector.close()
        log.info("Resources released. Goodbye!")


if __name__ == "__main__":
    main()
