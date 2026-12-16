"""Control the system volume with a thumb-index finger distance gesture.

Built directly on the training script "volume using gesture control.py":

- OpenCV captures the webcam frame and flips it for a mirror view.
- MediaPipe Hands finds the hand landmarks.
- The distance between the thumb tip (landmark 4) and index finger tip
  (landmark 8) is mapped to the system volume range with numpy.interp.
- pycaw (Windows Core Audio) sets the master volume and a bar shows the level.

The original detection and mapping approach is preserved. Additions are
cleaner structure, status messages, input checks and safe resource cleanup.

Operating system note: pycaw and comtypes use the Windows Core Audio API,
so system volume control only works on Windows.
"""

import argparse
import sys
from math import hypot

import cv2 as cv
import numpy as np

try:
    import mediapipe as mp
except ImportError:
    mp = None

WINDOW_NAME = "Gesture Volume Controller"

# Mapping constants from the original script
MIN_DISTANCE = 20     # pixels mapped to the minimum system volume
MAX_DISTANCE = 100    # pixels mapped to the maximum system volume
BAR_X_LEFT = 50
BAR_X_RIGHT = 85
BAR_TOP = 150
BAR_BOTTOM = 400


def setup_volume_control():
    """Return (volume, min_volume, max_volume) using pycaw on Windows."""
    if sys.platform != "win32":
        raise RuntimeError(
            "System volume control uses pycaw/comtypes (Windows Core Audio), "
            "so this application currently runs on Windows only. "
            "See the README for platform details."
        )
    try:
        from ctypes import cast, POINTER
        from comtypes import CLSCTX_ALL
        from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    except ImportError as error:
        raise RuntimeError(
            "pycaw/comtypes are not installed. Run: pip install -r requirements.txt"
        ) from error

    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    volume = cast(interface, POINTER(IAudioEndpointVolume))
    min_volume, max_volume = volume.GetVolumeRange()[:2]
    return volume, min_volume, max_volume


def create_hands_detector():
    """Create the MediaPipe Hands detector and drawing helpers."""
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands()
    connections = mp_hands.HAND_CONNECTIONS
    draw_utils = mp.solutions.drawing_utils
    return hands, connections, draw_utils


def find_hand_landmarks(frame, hands, connections, draw_utils):
    """Detect hands in the frame and return landmarks as [id, x, y] rows.

    This mirrors the original lmList construction: pixel coordinates are
    scaled from MediaPipe's normalised values using the frame size, and the
    landmarks are drawn on the frame.
    """
    frame_rgb = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
    results = hands.process(frame_rgb)

    landmark_list = []
    if results.multi_hand_landmarks:
        height, width, _ = frame.shape
        for hand_landmarks in results.multi_hand_landmarks:
            for landmark_id, landmark in enumerate(hand_landmarks.landmark):
                x = int(landmark.x * width)
                y = int(landmark.y * height)
                landmark_list.append([landmark_id, x, y])
            draw_utils.draw_landmarks(frame, hand_landmarks, connections)

    return landmark_list


def update_volume(frame, landmark_list, volume, min_volume, max_volume):
    """Draw the gesture, map finger distance to volume and set system volume.

    Returns (distance, percentage).
    """
    # Thumb tip and index finger tip, as in the original script
    thumb_x, thumb_y = landmark_list[4][1], landmark_list[4][2]
    index_x, index_y = landmark_list[8][1], landmark_list[8][2]

    cv.circle(frame, (thumb_x, thumb_y), 13, (255, 0, 0), -1)
    cv.circle(frame, (index_x, index_y), 13, (255, 0, 0), -1)
    cv.line(frame, (thumb_x, thumb_y), (index_x, index_y), (0, 0, 255), 3)

    distance = hypot(index_x - thumb_x, index_y - thumb_y)

    # Map hand distance 20-100 px to the system volume range (original mapping)
    volume_level = np.interp(distance, [MIN_DISTANCE, MAX_DISTANCE], [min_volume, max_volume])
    # Visual volume bar: empty at the bottom, full at the top
    bar_top = int(np.interp(distance, [0, MAX_DISTANCE], [BAR_BOTTOM, BAR_TOP]))
    percentage = int(np.interp(distance, [0, MAX_DISTANCE], [0, 100]))

    volume.SetMasterVolumeLevel(volume_level, None)

    # Volume bar from the original script
    cv.rectangle(frame, (BAR_X_LEFT, BAR_TOP), (BAR_X_RIGHT, BAR_BOTTOM), (0, 0, 255), 4)
    cv.rectangle(frame, (BAR_X_LEFT, bar_top), (BAR_X_RIGHT, BAR_BOTTOM), (0, 255, 0), -1)
    cv.putText(frame, f"{percentage}%", (10, 40), cv.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 98), 3)

    return distance, percentage


def draw_status(frame, hand_found, distance=None, percentage=None):
    """Draw status information next to the volume bar."""
    if hand_found:
        lines = [
            "Thumb + index distance controls volume",
            f"Distance: {int(distance)} px   Volume: {percentage}%",
            "ESC / q: quit",
        ]
    else:
        lines = [
            "Show your thumb and index finger to the camera",
            "No hand detected",
            "ESC / q: quit",
        ]

    for index, line in enumerate(lines):
        cv.putText(
            frame,
            line,
            (110, 35 + 30 * index),
            cv.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2,
        )


def run(args):
    try:
        volume, min_volume, max_volume = setup_volume_control()
    except RuntimeError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    if mp is None:
        print(
            "Error: mediapipe is not installed. Run: pip install -r requirements.txt",
            file=sys.stderr,
        )
        return 1

    hands, connections, draw_utils = create_hands_detector()

    camera = cv.VideoCapture(args.camera)
    if not camera.isOpened():
        print(f"Error: could not open webcam {args.camera}.", file=sys.stderr)
        return 1

    try:
        while True:
            ok, frame = camera.read()
            if not ok:
                print("Error: failed to read a frame from the webcam.", file=sys.stderr)
                break

            frame = cv.flip(frame, 1)  # mirror effect from the original script
            landmark_list = find_hand_landmarks(frame, hands, connections, draw_utils)

            if landmark_list:
                distance, percentage = update_volume(
                    frame, landmark_list, volume, min_volume, max_volume
                )
                draw_status(frame, True, distance, percentage)
            else:
                draw_status(frame, False)

            cv.imshow(WINDOW_NAME, frame)

            key = cv.waitKey(1) & 0xFF
            if key in (27, ord("q")):
                break
    finally:
        camera.release()
        cv.destroyAllWindows()

    return 0


def parse_args():
    parser = argparse.ArgumentParser(description="Control Windows system volume with a hand gesture.")
    parser.add_argument("--camera", type=int, default=0, help="Webcam index (default: 0)")
    return parser.parse_args()


def main():
    return run(parse_args())


if __name__ == "__main__":
    sys.exit(main())
