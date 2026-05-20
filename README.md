# 🖐 Hand Gesture Screen Controller

A real-time hand gesture recognition system that lets you control your computer's mouse cursor, clicks, and scrolling using only your hand — powered by **MediaPipe**, **OpenCV**, and **PyAutoGUI**.

![Python](https://img.shields.io/badge/Python-3.8+-blue?logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8+-green?logo=opencv&logoColor=white)
![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10+-orange)

---

## ✨ Features

| Gesture | Action |
|---|---|
| ☝️ Index finger up | Move mouse cursor |
| 🤏 Thumb + Index pinch | Left click |
| ✌️ Two fingers (index + middle) | Scroll up / down |
| 🤟 Three fingers (index + middle + ring) | Right click |
| 🖐 Open palm | Pause tracking |

- **Real-time** webcam processing at 30 FPS
- **Multi-hand** detection (up to 2 hands)
- **Exponential smoothing** for jitter-free cursor movement
- **Gesture stabilization** to prevent accidental clicks
- **Settings GUI** to customize sensitivity before launch
- **FPS counter** and gesture label overlay

---

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- A working webcam

### Installation

```bash
# Clone or navigate to the project
cd Screen-Controller

# Create a virtual environment (recommended)
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/macOS

# Install dependencies
pip install -r requirements.txt
```

### Download the Hand Landmarker Model

The project requires MediaPipe's hand landmarker model (~5 MB):

**Windows (PowerShell):**
```powershell
New-Item -ItemType Directory -Path models -Force
Invoke-WebRequest -Uri "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task" -OutFile "models/hand_landmarker.task"
```

**Linux/macOS:**
```bash
mkdir -p models
curl -L -o models/hand_landmarker.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task
```

### Running

```bash
python -m src.main
```

**Options:**
```
--no-gui     Skip the settings GUI, use defaults
--camera N   Override camera index (default: 0)
```

Example:
```bash
python -m src.main --no-gui --camera 1
```

### Controls

- Press **`q`** to quit the application

---

## 📁 Project Structure

```
Screen-Controller/
├── requirements.txt
├── README.md
├── models/
│   └── hand_landmarker.task   # Downloaded model
└── src/
    ├── __init__.py
    ├── config.py              # All tunable constants
    ├── hand_detector.py       # MediaPipe HandLandmarker wrapper
    ├── gesture_recognizer.py  # Gesture classification logic
    ├── gesture_stabilizer.py  # Debounce & cooldown
    ├── cursor_controller.py   # Mouse control with smoothing
    ├── display_overlay.py     # Visual feedback rendering
    ├── gui_config.py          # Tkinter settings GUI
    └── main.py                # Entry point & main loop
```

---

## ⚙️ Configuration

All parameters are in `src/config.py`:

| Parameter | Default | Description |
|---|---|---|
| `SMOOTHING_FACTOR` | 0.35 | Cursor smoothing (0 = smooth, 1 = raw) |
| `PINCH_THRESHOLD` | 0.045 | Distance for pinch detection |
| `CLICK_HOLD_FRAMES` | 12 | Frames to hold before click fires |
| `CLICK_COOLDOWN_FRAMES` | 20 | Cooldown frames between clicks |
| `FRAME_MARGIN` | 0.12 | Camera frame margin for cursor mapping |
| `MAX_HANDS` | 2 | Maximum hands to detect |

You can also adjust these via the Settings GUI that appears at startup.

---

## 🛠 Tech Stack

- **Python 3.8+**
- **OpenCV** — webcam capture & display
- **MediaPipe Hands** — 21-point hand landmark detection
- **PyAutoGUI** — cross-platform mouse control
- **NumPy** — coordinate interpolation & smoothing
- **Tkinter** — settings GUI (built-in)

---

## 📝 How It Works

1. **Capture** a frame from the webcam and mirror it
2. **Detect** hands using MediaPipe (21 landmarks per hand)
3. **Classify** the gesture based on finger positions:
   - Finger "extended" = fingertip y < PIP joint y
   - Thumb uses x-axis comparison (accounts for handedness)
   - Pinch = thumb-index tip distance below threshold
4. **Stabilize** — only act when the same gesture is held for N frames
5. **Execute** — move cursor / click / scroll via PyAutoGUI
6. **Display** — overlay bounding boxes, landmarks, and labels

---

## 📄 License

This project is open-source. Feel free to use and modify.
