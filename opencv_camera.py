import cv2
import time
import os
from datetime import datetime

# Simple zoomable camera window
# Controls:
#  - '+' or '=' : zoom in
#  - '-'        : zoom out
#  - 's'        : save a photo to current directory (photo-YYYYmmdd-HHMMSS.jpg)
#  - 'q' or ESC : quit

WINDOW_NAME = "Jarvis Camera"


def clamp(val, lo, hi):
    return max(lo, min(hi, val))


def crop_and_resize(frame, zoom):
    if zoom <= 1.0:
        return frame
    h, w = frame.shape[:2]
    # Compute crop size
    new_w = int(w / zoom)
    new_h = int(h / zoom)
    x1 = (w - new_w) // 2
    y1 = (h - new_h) // 2
    x2 = x1 + new_w
    y2 = y1 + new_h
    cropped = frame[y1:y2, x1:x2]
    resized = cv2.resize(cropped, (w, h), interpolation=cv2.INTER_LINEAR)
    return resized


def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("ERROR: Could not open camera")
        return

    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
    zoom = 1.0
    max_zoom = 3.0
    min_zoom = 1.0

    last_saved = 0.0

    while True:
        ret, frame = cap.read()
        if not ret:
            print("ERROR: Failed to read frame")
            break

        display = crop_and_resize(frame, zoom)
        cv2.imshow(WINDOW_NAME, display)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or key == 27:  # 'q' or ESC
            break
        elif key in (ord('+'), ord('=')):
            zoom = clamp(zoom + 0.1, min_zoom, max_zoom)
        elif key == ord('-'):
            zoom = clamp(zoom - 0.1, min_zoom, max_zoom)
        elif key == ord('s'):
            now = time.time()
            if now - last_saved > 0.5:
                last_saved = now
                ts = datetime.now().strftime('%Y%m%d-%H%M%S')
                filename = f"photo-{ts}.jpg"
                cv2.imwrite(filename, display)
                print(f"Saved {filename}")

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
