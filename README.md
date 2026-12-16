# Gesture Volume Controller

Control your computer's volume with a simple hand gesture. The application uses a webcam, MediaPipe Hands and OpenCV to measure the distance between your thumb tip and index finger tip, then maps that distance to the system master volume and shows a live volume bar.

This project is based on my OpenCV training script `volume using gesture control.py` and keeps its original gesture-detection approach (MediaPipe Hands) and dependencies (pycaw/comtypes on Windows).

## Features

- Real-time webcam interaction with a mirrored preview.
- Hand landmark detection using MediaPipe Hands, with the skeleton drawn on the video.
- Volume mapped from thumb tip (landmark 4) to index finger tip (landmark 8) distance using the original `20` to `100` pixel range.
- Visual volume bar and percentage readout, plus distance and status text.
- "No hand detected" message when no hand is in view.
- Clean exit with `ESC` or `q`; camera and windows are released in a `finally` block.
- Clear error messages for missing dependencies, missing camera and unsupported operating systems.

## Operating System Support

**System volume control is Windows-only** because the original implementation uses `pycaw` and `comtypes`, which talk to the Windows Core Audio API.

| Platform | Volume control | Notes |
| --- | --- | --- |
| Windows | Supported | Uses `pycaw.pycaw.AudioUtilities` and `IAudioEndpointVolume` to set the master volume. |
| macOS | Not supported | Would need a CoreAudio wrapper such as `pyobjc`/`AppKit` or `osascript`; not implemented here. |
| Linux | Not supported | Would need PulseAudio (`pactl`/`pulsectl`) or ALSA; not implemented here. |

`requirements.txt` installs `pycaw` and `comtypes` only on Windows (`sys_platform == "win32"`). On macOS/Linux the program exits with a clear message instead of crashing.

## Demonstration

> Screenshots and GIFs are not included yet. See [demonstrations/README.md](demonstrations/README.md) for capture instructions.

Good captures for this project:

- Screenshot with a hand visible, landmarks drawn, the volume bar partly filled and the percentage readable.
- GIF of the thumb and index finger spreading apart and the green volume bar rising while the percentage increases.
- Screenshot of the "No hand detected" state.

## Technologies Used

- Python 3
- OpenCV (`opencv-python`)
- MediaPipe (`mediapipe`) — hand landmark detection
- NumPy — `numpy.interp` for mapping distance to volume
- pycaw and comtypes — Windows system volume (Windows only)

## Computer Vision Concepts

- Webcam capture and horizontal flipping (`cv.VideoCapture`, `cv.flip`)
- BGR to RGB conversion for MediaPipe (`cv.cvtColor`)
- Hand landmark detection with `mediapipe.solutions.hands`
- Drawing landmarks and connections
- Euclidean distance between landmarks (`math.hypot`)
- Linear interpolation to map gesture distance to volume levels (`numpy.interp`)

## Installation

> Use a Python version for which MediaPipe provides wheels (Python 3.10-3.12 are good choices at the time of writing). On very new Python versions `pip install mediapipe` may fail to find a compatible wheel.

1. Clone the repository and enter its folder:

   ```bash
   git clone https://github.com/<your-username>/gesture-volume-controller.git
   cd gesture-volume-controller
   ```

2. (Recommended) Create a virtual environment:

   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS / Linux
   source .venv/bin/activate
   ```

3. Install the dependencies (on Windows this includes pycaw and comtypes):

   ```bash
   pip install -r requirements.txt
   ```

### Dependencies

- `opencv-python>=4.8`
- `numpy>=1.24`
- `mediapipe>=0.10`
- `pycaw` (Windows only)
- `comtypes` (Windows only)

## Execution

Run on a Windows machine with a webcam:

```bash
python src/volume_controller.py
```

Hold your hand in front of the camera so the thumb and index finger are visible. Move them closer together to lower the volume and further apart to raise it. The volume bar on the left fills up as the distance increases; the percentage is shown at the top-left and the measured distance is printed in the status line.

Press `ESC` or `q` in the video window to quit.

Use a different camera:

```bash
python src/volume_controller.py --camera 1
```

### Command-line options

| Option | Description |
| --- | --- |
| `--camera N` | Webcam index (default: `0`) |

## How It Works

1. Each webcam frame is flipped horizontally and converted from BGR to RGB for MediaPipe.
2. MediaPipe Hands returns 21 landmarks for each detected hand. The code converts the normalised landmark positions to pixel coordinates and draws the hand skeleton.
3. If a hand is present, the thumb tip (landmark 4) and index finger tip (landmark 8) are joined by a red line and marked with blue circles.
4. The pixel distance between them is calculated with `math.hypot`.
5. `numpy.interp(distance, [20, 100], [min_volume, max_volume])` maps the distance to the Windows master volume range and `SetMasterVolumeLevel` applies it.
6. The same distance is mapped to a bar height (0-100 -> bottom-top) and a percentage for display.

This is the same logic as the original training script; the mapping constants `20` and `100` and the bar coordinates `(50,150)-(85,400)` are preserved.

## Project Structure

```text
gesture-volume-controller/
├── README.md
├── requirements.txt
├── .gitignore
├── LICENSE
├── src/
│   └── volume_controller.py
├── learning_exercises/
│   └── volume_using_gesture_control.py
└── demonstrations/
    └── README.md
```

The `learning_exercises/volume_using_gesture_control.py` script is the original class script, kept unchanged for reference (it also requires Windows, a webcam and the dependencies above).

## Known Limitations

- **Windows only:** volume control fails with a clear message on macOS and Linux (see Operating System Support).
- Distance-to-volume mapping uses fixed pixel thresholds (20-100 px), so it works best when the hand is at a consistent distance from the camera. Moving closer or further changes the range.
- Only the first detected hand's landmarks are used for the gesture; with multiple hands the result follows the first hand in the list.
- MediaPipe runs in its default single-hand/multi-hand configuration from the original script; performance depends on the CPU.
- Volume updates on every frame with no smoothing, so the volume can jitter slightly when the hand is unsteady.
- `mediapipe.solutions` is used as in the original script; very new MediaPipe releases may deprecate this API, so a compatible version is recommended.
- **Validation note:** the code was syntax-checked and the non-Windows error path was run on macOS. Full runtime behaviour (MediaPipe hand tracking, pycaw volume changes, webcam loop) was **not** tested because the build environment has no Windows, no webcam and no MediaPipe wheel installed.

## Future Improvements

- Add platform-specific volume backends (CoreAudio on macOS, PulseAudio on Linux) behind the same interface.
- Add smoothing (moving average) on the measured distance for steadier volume changes.
- Show the current Windows volume as a percentage alongside the mapped value.
- Add a calibration step so the min/max distance matches the user's hand size.
- Add a mute gesture (for example, a closed fist).

## Acknowledgements

This project builds on my OpenCV training script `volume using gesture control.py`. The MediaPipe hand-landmark approach, thumb/index distance measurement, `numpy.interp` volume mapping and volume bar layout come from the original script; the wrapper structure, status messages, error handling and resource cleanup were added to make it a complete, presentable application.
