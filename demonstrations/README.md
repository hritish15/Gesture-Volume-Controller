# Demonstration Capture Guide

No screenshots or GIFs have been captured yet. This file explains how to record them and what to expect.

## Requirements for Recording

- A **Windows** PC with a working webcam and speakers/headphones.
- A Python version with MediaPipe wheels available (3.10-3.12 recommended).
- Dependencies installed: `pip install -r requirements.txt`.
- Good lighting on your hand and a plain background.

## 1. Hand Detected and Volume Control

**Run:**

```bash
python src/volume_controller.py
```

**Expected output:** A window titled `Gesture Volume Controller` opens with the mirrored webcam feed. When your hand is visible, MediaPipe draws the hand skeleton; blue circles mark the thumb tip and index finger tip, joined by a red line. The left side shows a red-outlined bar filled from the bottom in green, with a percentage near the top-left. The status text lists the measured distance in pixels and the volume percentage.

**Screenshots to capture:**

1. Hand visible with the skeleton drawn, the bar about half full, and the percentage and distance readable.
2. A second screenshot with the fingers spread wide (bar near the top, percentage near 100%).

**Good GIF idea:** Start with the thumb and index finger close together (low volume), slowly spread them apart so the bar rises and the percentage climbs, then bring them back together. Keep it to about 6-10 seconds.

## 2. No Hand Detected

**Run:** same command, with your hand out of the frame.

**Expected output:** The status text reads "Show your thumb and index finger to the camera" and "No hand detected"; the skeleton and volume bar are not drawn.

**Screenshot to capture:** the no-hand state.

## 3. Pressing ESC to Quit

**Expected output:** Pressing `ESC` or `q` closes the window and releases the webcam cleanly without a traceback.

## Notes

- Do not fabricate screenshots on macOS/Linux; the app intentionally exits there with a Windows-only message.
- Avoid showing the Windows system volume pop-up if you want the GIF to focus on the in-app bar, or include it as proof of real volume changes (optional).
- Only add captured files to this folder after recording.
