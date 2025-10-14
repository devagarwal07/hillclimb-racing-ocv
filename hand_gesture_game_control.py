"""
Hill Climb Racing Hand Gesture Controller
Uses webcam and hand gestures to control the game:
- Open palm → Accelerate (Up Arrow)
- Closed fist → Brake/Reverse (Down Arrow)
- Neutral → Release keys
"""

import cv2
import mediapipe as mp
import pyautogui
import numpy as np
from collections import deque
import time

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles

# Gesture smoothing settings
SMOOTHING_FRAMES = 3  # Number of consistent frames needed to change gesture
gesture_history = deque(maxlen=SMOOTHING_FRAMES)

# Key state tracking to avoid spamming
current_key_pressed = None

# Color scheme for visual feedback
COLOR_ACCELERATE = (0, 255, 0)  # Green
COLOR_BRAKE = (0, 0, 255)  # Red
COLOR_NEUTRAL = (255, 255, 0)  # Cyan
COLOR_TEXT = (255, 255, 255)  # White


def count_extended_fingers(hand_landmarks, handedness):
    """
    Count how many fingers are extended.
    Returns a count from 0-5.
    """
    finger_tips = [
        mp_hands.HandLandmark.THUMB_TIP,
        mp_hands.HandLandmark.INDEX_FINGER_TIP,
        mp_hands.HandLandmark.MIDDLE_FINGER_TIP,
        mp_hands.HandLandmark.RING_FINGER_TIP,
        mp_hands.HandLandmark.PINKY_TIP
    ]
    
    finger_pips = [
        mp_hands.HandLandmark.THUMB_IP,
        mp_hands.HandLandmark.INDEX_FINGER_PIP,
        mp_hands.HandLandmark.MIDDLE_FINGER_PIP,
        mp_hands.HandLandmark.RING_FINGER_PIP,
        mp_hands.HandLandmark.PINKY_PIP
    ]
    
    extended_count = 0
    
    # Check each finger
    for i, (tip, pip) in enumerate(zip(finger_tips, finger_pips)):
        tip_y = hand_landmarks.landmark[tip].y
        pip_y = hand_landmarks.landmark[pip].y
        
        # For thumb, check x-coordinate instead (special case)
        if i == 0:
            tip_x = hand_landmarks.landmark[tip].x
            thumb_mcp_x = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_MCP].x
            
            # Check if thumb is extended based on hand orientation
            if handedness == "Right":
                if tip_x < thumb_mcp_x:
                    extended_count += 1
            else:  # Left hand
                if tip_x > thumb_mcp_x:
                    extended_count += 1
        else:
            # For other fingers, check if tip is above pip (extended)
            if tip_y < pip_y:
                extended_count += 1
    
    return extended_count


def recognize_gesture(hand_landmarks, handedness):
    """
    Recognize gesture based on extended fingers.
    Returns: 'open', 'closed', or 'neutral'
    """
    extended_fingers = count_extended_fingers(hand_landmarks, handedness)
    
    # Open palm: 4-5 fingers extended
    if extended_fingers >= 4:
        return 'open'
    # Closed fist: 0-1 fingers extended
    elif extended_fingers <= 1:
        return 'closed'
    # Neutral: anything in between
    else:
        return 'neutral'


def get_smoothed_gesture(current_gesture):
    """
    Apply smoothing by requiring consistent gesture over multiple frames.
    """
    gesture_history.append(current_gesture)
    
    # If we don't have enough history yet, return neutral
    if len(gesture_history) < SMOOTHING_FRAMES:
        return 'neutral'
    
    # Check if all recent gestures are the same
    if all(g == current_gesture for g in gesture_history):
        return current_gesture
    
    # If gestures are inconsistent, return the most recent confirmed gesture
    # or neutral if nothing is confirmed
    return list(gesture_history)[-1] if gesture_history else 'neutral'


def control_game(gesture):
    """
    Send appropriate key press/release to the game based on gesture.
    Uses proper keyDown/keyUp logic to avoid spamming.
    """
    global current_key_pressed
    
    if gesture == 'open':
        target_key = 'right'
    elif gesture == 'closed':
        target_key = 'left'
    else:
        target_key = None
    
    # Only make changes if the key state needs to change
    if target_key != current_key_pressed:
        # Release currently pressed key if any
        if current_key_pressed:
            pyautogui.keyUp(current_key_pressed)
        
        # Press new key if needed
        if target_key:
            pyautogui.keyDown(target_key)
        
        current_key_pressed = target_key


def get_gesture_info(gesture):
    """
    Return display information for the current gesture.
    """
    if gesture == 'open':
        return "ACCELERATE", COLOR_ACCELERATE
    elif gesture == 'closed':
        return "BRAKE/REVERSE", COLOR_BRAKE
    else:
        return "NEUTRAL", COLOR_NEUTRAL


def main():
    """
    Main function to run the hand gesture controller.
    """
    global current_key_pressed
    
    # Initialize webcam
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 30)
    
    # Initialize MediaPipe Hands
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7
    )
    
    print("=" * 60)
    print("Hand Gesture Game Controller - Hill Climb Racing")
    print("=" * 60)
    print("Controls:")
    print("  🖐️  Open Palm (4-5 fingers) → ACCELERATE (Up Arrow)")
    print("  ✊  Closed Fist (0-1 fingers) → BRAKE/REVERSE (Down Arrow)")
    print("  🤚  Neutral (2-3 fingers)    → RELEASE")
    print()
    print("Press ESC to exit")
    print("=" * 60)
    
    # FPS calculation
    fps_time = time.time()
    fps_counter = 0
    current_fps = 0
    
    try:
        while cap.isOpened():
            success, frame = cap.read()
            if not success:
                print("Failed to read from webcam")
                break
            
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Convert BGR to RGB for MediaPipe
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Process the frame for hand detection
            results = hands.process(rgb_frame)
            
            current_gesture = 'neutral'
            gesture_label = "NO HAND DETECTED"
            gesture_color = COLOR_NEUTRAL
            
            # If hand(s) detected
            if results.multi_hand_landmarks and results.multi_handedness:
                for hand_landmarks, handedness_info in zip(
                    results.multi_hand_landmarks, 
                    results.multi_handedness
                ):
                    # Draw hand landmarks
                    mp_drawing.draw_landmarks(
                        frame,
                        hand_landmarks,
                        mp_hands.HAND_CONNECTIONS,
                        mp_drawing_styles.get_default_hand_landmarks_style(),
                        mp_drawing_styles.get_default_hand_connections_style()
                    )
                    
                    # Get handedness (Left or Right)
                    handedness = handedness_info.classification[0].label
                    
                    # Recognize gesture
                    raw_gesture = recognize_gesture(hand_landmarks, handedness)
                    
                    # Apply smoothing
                    current_gesture = get_smoothed_gesture(raw_gesture)
                    
                    # Get display info
                    gesture_label, gesture_color = get_gesture_info(current_gesture)
                    
                    # Control the game
                    control_game(current_gesture)
                    
                    # Display finger count for debugging
                    finger_count = count_extended_fingers(hand_landmarks, handedness)
                    cv2.putText(
                        frame,
                        f"Fingers: {finger_count}",
                        (10, 120),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        COLOR_TEXT,
                        2
                    )
                    
                    break  # Only process first hand
            else:
                # No hand detected, release all keys
                control_game('neutral')
            
            # Calculate FPS
            fps_counter += 1
            if time.time() - fps_time >= 1.0:
                current_fps = fps_counter
                fps_counter = 0
                fps_time = time.time()
            
            # Draw status panel background
            overlay = frame.copy()
            cv2.rectangle(overlay, (0, 0), (640, 100), (0, 0, 0), -1)
            cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
            
            # Display gesture status with color
            cv2.putText(
                frame,
                f"Action: {gesture_label}",
                (10, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.0,
                gesture_color,
                3
            )
            
            # Display FPS
            cv2.putText(
                frame,
                f"FPS: {current_fps}",
                (10, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                COLOR_TEXT,
                2
            )
            
            # Display instructions
            cv2.putText(
                frame,
                "Press ESC to exit",
                (420, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (200, 200, 200),
                1
            )
            
            # Visual indicator for current control
            indicator_x = 550
            indicator_y = 30
            cv2.circle(frame, (indicator_x, indicator_y), 20, gesture_color, -1)
            cv2.circle(frame, (indicator_x, indicator_y), 22, COLOR_TEXT, 2)
            
            # Show the frame
            cv2.imshow('Hand Gesture Game Controller', frame)
            
            # Check for ESC key to exit
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC key
                break
    
    finally:
        # Cleanup: release any pressed keys
        if current_key_pressed:
            pyautogui.keyUp(current_key_pressed)
            current_key_pressed = None
        
        # Release resources
        hands.close()
        cap.release()
        cv2.destroyAllWindows()
        
        print("\nController stopped. Goodbye!")


if __name__ == "__main__":
    # Set PyAutoGUI safety features
    pyautogui.FAILSAFE = True  # Move mouse to corner to abort
    pyautogui.PAUSE = 0.01  # Small pause between actions
    
    main()
