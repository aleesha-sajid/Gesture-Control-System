# Gesture Control System

## Overview
The Gesture Control System is a computer vision-based project that allows users to control computer operations using hand gestures through a laptop's built-in camera.

It uses real-time hand tracking and gesture recognition to perform actions such as cursor movement, left-clicking, right-clicking, and scrolling.

## Features
- Real-time hand detection and tracking.
- Cursor movement using hand gestures.
- Left-click using a pinch gesture.
- Right-click using a two-finger gesture.
- Scrolling using an open-hand gesture.
- Fist gesture to stop cursor movement.

## Technologies Used
- Python
- OpenCV
- MediaPipe
- PyAutoGUI

## How It Works
1. The laptop camera captures live video.
2. MediaPipe detects and tracks hand landmarks.
3. The system identifies hand gestures.
4. Recognized gestures are mapped to computer actions.
5. PyAutoGUI performs the corresponding operations.

## Installation
Install the required Python libraries:

```bash
pip install opencv-python mediapipe pyautogui
```

## How to Run
Run the main Python file:

```bash
python main.py
```

## Project Purpose
This project explores human-computer interaction through computer vision, providing a touch-free way to control basic computer operations.

## Project Preview

![Gesture Control System](gesture-control-demo.png)

## Author
Aleesha Sajid
