# Hill Climb Racing Hand Gesture Controller

Control Hill Climb Racing (or any game) using hand gestures detected through your webcam!

## Features

✅ **Real-time hand gesture recognition** using MediaPipe  
✅ **Three gesture controls:**
- 🖐️ **Open Palm** (4-5 fingers extended) → Accelerate (Up Arrow)
- ✊ **Closed Fist** (0-1 fingers extended) → Brake/Reverse (Down Arrow)
- 🤚 **Neutral** (2-3 fingers) → Release all keys

✅ **Smart gesture smoothing** - Requires consistent gesture for 3 frames to prevent jitter  
✅ **Proper key management** - Uses keyDown/keyUp to avoid spamming  
✅ **Visual feedback** - Shows current action with color coding  
✅ **FPS counter** - Monitor performance in real-time  
✅ **Clean exit** - Press ESC to quit safely  

## Installation

1. **Install Python 3.8 or higher**

2. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

   Or install manually:
   ```powershell
   pip install opencv-python mediapipe pyautogui numpy
   ```

## Usage

1. **Start the script:**
   ```powershell
   python hand_gesture_game_control.py
   ```

2. **Position your hand in front of the webcam** - Make sure it's well-lit

3. **Launch Hill Climb Racing** (or any game that uses Up/Down arrow keys)

4. **Control with gestures:**
   - Show an **open palm** to accelerate
   - Make a **closed fist** to brake/reverse
   - Show 2-3 fingers or remove your hand for neutral

5. **Press ESC** in the camera window to exit

## Tips for Best Results

🎯 **Lighting:** Make sure your hand is well-lit for better detection  
🎯 **Distance:** Keep your hand 1-2 feet from the camera  
🎯 **Background:** Plain backgrounds work best  
🎯 **Gesture:** Make clear, distinct gestures for reliable recognition  
🎯 **Focus:** Click on the game window to ensure it receives key presses  

## Visual Feedback

- **Green** = Accelerating (Up Arrow pressed)
- **Red** = Braking/Reversing (Down Arrow pressed)
- **Cyan** = Neutral (No keys pressed)
- **Colored circle** in top-right shows current control state
- **Finger count** displayed for debugging

## Troubleshooting

**Camera not working?**
- Check if another application is using the webcam
- Try changing camera index: `cap = cv2.VideoCapture(1)` in the code

**Game not responding?**
- Make sure the game window is focused (click on it)
- Some games may require administrator privileges

**Low FPS?**
- Close other applications
- Reduce camera resolution in the code
- Lower MediaPipe confidence thresholds

**Gestures not recognized?**
- Ensure good lighting
- Keep hand clearly visible
- Try adjusting `SMOOTHING_FRAMES` (less = more responsive, but jittery)

## Configuration

You can adjust these settings in the code:

- `SMOOTHING_FRAMES` (line 17): Number of consistent frames needed (default: 3)
- Camera resolution (lines 127-128): Default 640x480
- Detection confidence (lines 133-134): Default 0.7
- Finger thresholds (lines 153-156): Adjust for open/closed detection

## Safety

- **PyAutoGUI Failsafe**: Move mouse to any corner to emergency stop
- **ESC key**: Always available to exit cleanly
- **Proper cleanup**: All keys are released on exit

## Requirements

- Python 3.8+
- Webcam
- Windows (tested), but should work on macOS/Linux
- Hill Climb Racing or any game using arrow keys

## Credits

Built using:
- **OpenCV** - Computer vision
- **MediaPipe** - Hand tracking
- **PyAutoGUI** - Keyboard simulation

## License

Free to use and modify for personal projects!

---

**Enjoy playing Hill Climb Racing hands-free! 🚗💨**
