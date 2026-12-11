import time
from datetime import datetime
import cv2
import numpy as np
import mediapipe as mp

mp_hands = mp.solutions.hands

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.6,
)

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

cv2.namedWindow("Gesture Draw", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Gesture Draw", 1000, 600)

HEADER_H = 80
SMOOTHING = 0.35
MAX_UNDO = 30
ERASER = (0, 0, 0)
COLORS = [
    ("Red", (0, 0, 255)),
    ("Blue", (255, 0, 0)),
    ("Green", (0, 200, 0)),
    ("Yellow", (0, 255, 255)),
    ("White", (255, 255, 255)),
    ("Eraser", ERASER),
]

canvas = None
prev = None
palm_start = None
smooth = None
color = COLORS[0][1]
undo_stack = []
redo_stack = []

while True:
    success, frame = cap.read()
    if not success:
        continue

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape

    if canvas is None:
        canvas = np.zeros_like(frame)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    point = None
    mode = "NO HAND"
    erasing = (color == ERASER)

    if result.multi_hand_landmarks:
        lm = result.multi_hand_landmarks[0].landmark

        index_up = lm[8].y < lm[6].y
        middle_up = lm[12].y < lm[10].y
        ring_up = lm[16].y < lm[14].y
        pinky_up = lm[20].y < lm[18].y

        raw_x = lm[8].x * w
        raw_y = lm[8].y * h
        if smooth is None:
            smooth = (raw_x, raw_y)
        else:
            smooth = (
                smooth[0] + SMOOTHING * (raw_x - smooth[0]),
                smooth[1] + SMOOTHING * (raw_y - smooth[1]),
            )
        point = (int(smooth[0]), int(smooth[1]))

        if index_up and middle_up and ring_up and pinky_up:
            mode = "PALM - hold to clear"
            prev = None
            if palm_start is None:
                palm_start = time.time()
            if time.time() - palm_start >= 1.0:
                undo_stack.append(canvas.copy())
                redo_stack.clear()
                canvas = np.zeros_like(frame)
                palm_start = None
        else:
            palm_start = None

            if index_up and middle_up:
                mode = "SELECT"
                prev = None
                if point[1] < HEADER_H:
                    btn_w = w // len(COLORS)
                    i = min(point[0] // btn_w, len(COLORS) - 1)
                    color = COLORS[i][1]

            elif index_up and not middle_up:
                mode = "ERASE" if erasing else "DRAW"
                if point[1] > HEADER_H:
                    if prev is None:
                        undo_stack.append(canvas.copy())
                        if len(undo_stack) > MAX_UNDO:
                            undo_stack.pop(0)
                        redo_stack.clear()
                    else:
                        thickness = 40 if erasing else 8
                        cv2.line(canvas, prev, point, color, thickness, cv2.LINE_AA)
                    prev = point
                else:
                    prev = None
            else:
                mode = "PEN UP"
                prev = None
    else:
        prev = None
        palm_start = None
        smooth = None

    gray = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)
    _, mask = cv2.threshold(gray, 1, 255, cv2.THRESH_BINARY)
    frame[mask > 0] = canvas[mask > 0]

    btn_w = w // len(COLORS)
    for i, (name, c) in enumerate(COLORS):
        x1, x2 = i * btn_w, (i + 1) * btn_w
        if c == ERASER:
            cv2.rectangle(frame, (x1, 0), (x2, HEADER_H), (70, 70, 70), -1)
            cv2.putText(frame, "ERASER", (x1 + 8, 48),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        else:
            cv2.rectangle(frame, (x1, 0), (x2, HEADER_H), c, -1)
        if c == color:
            outline = (255, 255, 255) if c == ERASER else (0, 0, 0)
            cv2.rectangle(frame, (x1, 0), (x2, HEADER_H), outline, 4)

    if point is not None:
        if erasing:
            cv2.circle(frame, point, 20, (255, 255, 255), 2)
        else:
            cv2.circle(frame, point, 10, color, -1)
            cv2.circle(frame, point, 12, (0, 0, 0), 2)

    cv2.putText(frame, mode, (20, h - 20), cv2.FONT_HERSHEY_SIMPLEX,
                1, (255, 255, 255), 2)
    cv2.putText(frame, "u=undo  r=redo  s=save  c=clear  q=quit", (w - 520, h - 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

    cv2.imshow("Gesture Draw", frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break
    elif key == ord("c"):
        undo_stack.append(canvas.copy())
        redo_stack.clear()
        canvas = np.zeros_like(frame)
    elif key == ord("u") and undo_stack:
        redo_stack.append(canvas.copy())
        canvas = undo_stack.pop()
    elif key == ord("r") and redo_stack:
        undo_stack.append(canvas.copy())
        canvas = redo_stack.pop()
    elif key == ord("s"):
        name = datetime.now().strftime("drawing_%Y%m%d_%H%M%S.png")
        cv2.imwrite(name, frame)
        print("Saved", name)

cap.release()
cv2.destroyAllWindows()