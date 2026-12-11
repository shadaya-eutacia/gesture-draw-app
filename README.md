# Gesture Draw

Draw in the air with your index finger. A hand-gesture drawing app built with Python, OpenCV, MediaPipe and NumPy that works with just a webcam.

## Features

- Draw in the air using your index finger
- Choose colours with a hand gesture
- Erase with the eraser tool
- Smooth lines with finger-position smoothing
- Undo and redo your strokes
- Clear the canvas with an open palm
- Real-time hand tracking

## How to use

| Gesture | What it does |
|---|---|
| Index finger up | Draw |
| Index and middle fingers up | Select a colour or the eraser from the top bar |
| Open palm held for 1 second | Clear the canvas |
| Other hand shapes | Lift the pen (no drawing) |

Keyboard shortcuts: `u` undo, `r` redo, `s` save, `c` clear, `q` quit.

## Installation

You need Python 3.10 and a webcam.

```
git clone https://github.com/shadaya-eutacia/gesture-draw-app.git
cd gesture-draw-app
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
py main.py
```

Press `q` in the video window to quit.