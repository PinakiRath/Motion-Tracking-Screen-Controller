"""
GUI Configuration — Tkinter-based settings window that launches
before the main hand-tracking loop.
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional

import src.config as config


class GUIConfig:
    """
    Opens a settings dialog so the user can adjust key parameters
    before the tracking loop starts.
    """

    def __init__(self):
        self._root: Optional[tk.Tk] = None
        self._accepted = False

    # ------------------------------------------------------------------
    def show(self) -> bool:
        """
        Show the config dialog.  Returns True if the user clicked
        "Start", False if they closed the window.
        """
        self._root = tk.Tk()
        self._root.title("🖐 Hand Gesture Controller — Settings")
        self._root.resizable(False, False)
        self._root.configure(bg="#1e1e2e")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TLabel", background="#1e1e2e", foreground="#cdd6f4", font=("Segoe UI", 10))
        style.configure("TScale", background="#1e1e2e")
        style.configure("Header.TLabel", font=("Segoe UI", 14, "bold"), foreground="#89b4fa")
        style.configure("TButton", font=("Segoe UI", 11, "bold"), padding=8)
        style.configure("TLabelframe", background="#1e1e2e", foreground="#89b4fa")
        style.configure("TLabelframe.Label", background="#1e1e2e", foreground="#89b4fa", font=("Segoe UI", 10, "bold"))

        main = ttk.Frame(self._root, padding=20, style="TLabelframe")
        main.pack(fill="both", expand=True)

        # Header
        ttk.Label(main, text="🖐 Hand Gesture Controller", style="Header.TLabel").pack(pady=(0, 15))

        # ---- Camera ----
        cam_frame = ttk.LabelFrame(main, text="Camera", padding=10)
        cam_frame.pack(fill="x", pady=5)

        self._camera_var = tk.IntVar(value=config.CAMERA_INDEX)
        row = ttk.Frame(cam_frame, style="TLabelframe")
        row.pack(fill="x")
        ttk.Label(row, text="Camera Index:").pack(side="left")
        ttk.Spinbox(row, from_=0, to=5, textvariable=self._camera_var, width=5).pack(side="right")

        # ---- Smoothing ----
        smooth_frame = ttk.LabelFrame(main, text="Cursor Smoothing", padding=10)
        smooth_frame.pack(fill="x", pady=5)

        self._smooth_var = tk.DoubleVar(value=config.SMOOTHING_FACTOR)
        ttk.Label(smooth_frame, text=f"Smoothing Factor  (0 = very smooth, 1 = raw)").pack(anchor="w")
        ttk.Scale(smooth_frame, from_=0.05, to=1.0, variable=self._smooth_var, orient="horizontal").pack(fill="x")

        # ---- Click settings ----
        click_frame = ttk.LabelFrame(main, text="Click Settings", padding=10)
        click_frame.pack(fill="x", pady=5)

        self._hold_var = tk.IntVar(value=config.CLICK_HOLD_FRAMES)
        row2 = ttk.Frame(click_frame, style="TLabelframe")
        row2.pack(fill="x", pady=2)
        ttk.Label(row2, text="Click Hold Frames:").pack(side="left")
        ttk.Spinbox(row2, from_=3, to=30, textvariable=self._hold_var, width=5).pack(side="right")

        self._cooldown_var = tk.IntVar(value=config.CLICK_COOLDOWN_FRAMES)
        row3 = ttk.Frame(click_frame, style="TLabelframe")
        row3.pack(fill="x", pady=2)
        ttk.Label(row3, text="Click Cooldown Frames:").pack(side="left")
        ttk.Spinbox(row3, from_=5, to=60, textvariable=self._cooldown_var, width=5).pack(side="right")

        # ---- Pinch threshold ----
        pinch_frame = ttk.LabelFrame(main, text="Pinch Threshold", padding=10)
        pinch_frame.pack(fill="x", pady=5)

        self._pinch_var = tk.DoubleVar(value=config.PINCH_THRESHOLD)
        ttk.Label(pinch_frame, text="Distance threshold for thumb-index pinch").pack(anchor="w")
        ttk.Scale(pinch_frame, from_=0.02, to=0.1, variable=self._pinch_var, orient="horizontal").pack(fill="x")

        # ---- Max hands ----
        hands_frame = ttk.LabelFrame(main, text="Detection", padding=10)
        hands_frame.pack(fill="x", pady=5)

        self._maxhands_var = tk.IntVar(value=config.MAX_HANDS)
        row4 = ttk.Frame(hands_frame, style="TLabelframe")
        row4.pack(fill="x")
        ttk.Label(row4, text="Max Hands:").pack(side="left")
        ttk.Spinbox(row4, from_=1, to=4, textvariable=self._maxhands_var, width=5).pack(side="right")

        # ---- Start button ----
        btn = ttk.Button(main, text="▶  Start Tracking", command=self._on_start)
        btn.pack(pady=(15, 0), fill="x")

        # Center on screen
        self._root.update_idletasks()
        w = self._root.winfo_width()
        h = self._root.winfo_height()
        sw = self._root.winfo_screenwidth()
        sh = self._root.winfo_screenheight()
        self._root.geometry(f"+{(sw - w) // 2}+{(sh - h) // 2}")

        self._root.mainloop()
        return self._accepted

    # ------------------------------------------------------------------
    def _on_start(self):
        """Apply settings to the config module and close the dialog."""
        config.CAMERA_INDEX = self._camera_var.get()
        config.SMOOTHING_FACTOR = self._smooth_var.get()
        config.CLICK_HOLD_FRAMES = self._hold_var.get()
        config.CLICK_COOLDOWN_FRAMES = self._cooldown_var.get()
        config.PINCH_THRESHOLD = self._pinch_var.get()
        config.MAX_HANDS = self._maxhands_var.get()

        self._accepted = True
        self._root.destroy()
