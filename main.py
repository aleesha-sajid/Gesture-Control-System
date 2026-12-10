import cv2
import mediapipe as mp
import pyautogui
import math
import time



# =========================================================
# SCREEN SETUP
# =========================================================

screen_width, screen_height = pyautogui.size()


# =========================================================
# WEBCAM
# =========================================================

camera = cv2.VideoCapture(0)

camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)


# =========================================================
# MEDIAPIPE
# =========================================================

mp_hands = mp.solutions.hands

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

mp_draw = mp.solutions.drawing_utils


# =========================================================
# MOUSE VARIABLES
# =========================================================

previous_x = 0
previous_y = 0

smoothness = 0.5


# =========================================================
# SCROLL VARIABLES
# =========================================================

previous_scroll_y = 0


# =========================================================
# CLICK VARIABLES
# =========================================================

left_click_ready = True
right_click_ready = True


# =========================================================
# VISUAL EFFECT VARIABLES
# =========================================================

effect_timer = 0
effect_text = ""
effect_x = 0
effect_y = 0

last_gesture = ""


# =========================================================
# STARTUP SCREEN
# =========================================================

startup_start = time.time()


# =========================================================
# FPS VARIABLES
# =========================================================

fps = 0
fps_counter = 0
fps_start_time = time.time()


# =========================================================
# FINGER COUNTING
# =========================================================

def count_fingers(hand_landmarks):

    fingers = 0

    # -----------------------------------------------------
    # INDEX
    # -----------------------------------------------------

    if hand_landmarks.landmark[8].y < hand_landmarks.landmark[6].y:
        fingers += 1


    # -----------------------------------------------------
    # MIDDLE
    # -----------------------------------------------------

    if hand_landmarks.landmark[12].y < hand_landmarks.landmark[10].y:
        fingers += 1


    # -----------------------------------------------------
    # RING
    # -----------------------------------------------------

    if hand_landmarks.landmark[16].y < hand_landmarks.landmark[14].y:
        fingers += 1


    # -----------------------------------------------------
    # LITTLE
    # -----------------------------------------------------

    if hand_landmarks.landmark[20].y < hand_landmarks.landmark[18].y:
        fingers += 1


    # -----------------------------------------------------
    # THUMB
    # Distance-independent detection
    # -----------------------------------------------------

    thumb_tip = hand_landmarks.landmark[4]
    thumb_ip = hand_landmarks.landmark[3]

    wrist = hand_landmarks.landmark[0]
    middle_mcp = hand_landmarks.landmark[9]

    palm_size = math.sqrt(
        (wrist.x - middle_mcp.x) ** 2 +
        (wrist.y - middle_mcp.y) ** 2
    )

    thumb_distance = math.sqrt(
        (thumb_tip.x - thumb_ip.x) ** 2 +
        (thumb_tip.y - thumb_ip.y) ** 2
    )

    # Only add thumb when other four fingers are open
    if (
        fingers == 4
        and palm_size > 0
        and thumb_distance > palm_size * 0.20
    ):
        fingers += 1

    return fingers


# =========================================================
# CREATE GESTURE EFFECT
# =========================================================

def create_effect(text, x, y, duration=15):

    global effect_text
    global effect_x
    global effect_y
    global effect_timer

    effect_text = text
    effect_x = x
    effect_y = y
    effect_timer = duration


# =========================================================
# MAIN LOOP
# =========================================================

while True:

    success, frame = camera.read()

    if not success:

        print("Could not access camera")

        break


    # =====================================================
    # MIRROR CAMERA
    # =====================================================

    frame = cv2.flip(frame, 1)


    # =====================================================
    # CAMERA SIZE
    # =====================================================

    frame_height, frame_width, _ = frame.shape


    # =====================================================
    # FPS CALCULATION
    # =====================================================

    fps_counter += 1

    current_time = time.time()

    if current_time - fps_start_time >= 1:

        fps = fps_counter

        fps_counter = 0

        fps_start_time = current_time


    # =====================================================
    # CONVERT BGR TO RGB
    # =====================================================

    rgb_frame = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2RGB
    )


    # =====================================================
    # HAND DETECTION
    # =====================================================

    results = hands.process(rgb_frame)


    # =====================================================
    # DEFAULT DASHBOARD
    # =====================================================

    status = "NO HAND"

    action = "Waiting for hand..."

    finger_count = 0

    tracking_active = False


    # =====================================================
    # HAND DETECTED
    # =====================================================

    if results.multi_hand_landmarks:

        tracking_active = True

        for hand_landmarks in results.multi_hand_landmarks:


            # =================================================
            # DRAW HAND LANDMARKS
            # =================================================

            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )


            # =================================================
            # COUNT FINGERS
            # =================================================

            finger_count = count_fingers(
                hand_landmarks
            )


            # =================================================
            # INDEX FINGER
            # =================================================

            index_finger = hand_landmarks.landmark[8]


            # =================================================
            # THUMB
            # =================================================

            thumb = hand_landmarks.landmark[4]


            # =================================================
            # CAMERA COORDINATES
            # =================================================

            camera_x = int(
                index_finger.x * frame_width
            )

            camera_y = int(
                index_finger.y * frame_height
            )


            # =================================================
            # SCREEN COORDINATES
            # =================================================

            target_x = int(
                index_finger.x * screen_width
            )

            target_y = int(
                index_finger.y * screen_height
            )


            # =================================================
            # THUMB + INDEX DISTANCE
            # =================================================

            distance = math.sqrt(
                (index_finger.x - thumb.x) ** 2 +
                (index_finger.y - thumb.y) ** 2
            )


            # =================================================
            # DETERMINE GESTURE
            # =================================================

            current_gesture = ""


            # =================================================
            # FIST
            # =================================================

            if finger_count == 0:

                status = "FIST - STOP"

                action = "Cursor stopped"

                current_gesture = "FIST"


                left_click_ready = True
                right_click_ready = True


            # =================================================
            # OPEN HAND
            # =================================================

            elif finger_count == 5:

                status = "OPEN HAND"

                action = "Scrolling"

                current_gesture = "OPEN"


                current_scroll_y = (
                    hand_landmarks.landmark[9].y
                )


                scroll_difference = (
                    previous_scroll_y -
                    current_scroll_y
                )


                if abs(scroll_difference) > 0.01:

                    if scroll_difference > 0:

                        pyautogui.scroll(2)

                        action = "Scrolling UP"

                    else:

                        pyautogui.scroll(-2)

                        action = "Scrolling DOWN"


                previous_scroll_y = current_scroll_y


            # =================================================
            # PINCH
            # =================================================

            elif distance < 0.05:

                status = "PINCH"

                action = "LEFT CLICK"

                current_gesture = "PINCH"


                if left_click_ready:

                    pyautogui.click()

                    left_click_ready = False

                    create_effect(
                        "LEFT CLICK!",
                        camera_x,
                        camera_y,
                        15
                    )


            else:

                left_click_ready = True


            # =================================================
            # TWO FINGERS
            # =================================================

            if (
                finger_count == 2
                and distance > 0.08
            ):

                status = "TWO FINGERS"

                action = "RIGHT CLICK"

                current_gesture = "TWO"


                if right_click_ready:

                    pyautogui.rightClick()

                    right_click_ready = False

                    create_effect(
                        "RIGHT CLICK!",
                        camera_x,
                        camera_y,
                        15
                    )


            else:

                right_click_ready = True


            # =================================================
            # CURSOR MOVEMENT
            # =================================================

            if (
                finger_count != 0
                and finger_count != 5
            ):

                current_x = previous_x + (
                    target_x - previous_x
                ) * smoothness


                current_y = previous_y + (
                    target_y - previous_y
                ) * smoothness


                pyautogui.moveTo(
                    int(current_x),
                    int(current_y)
                )


                previous_x = current_x
                previous_y = current_y


                # Normal index movement
                if (
                    distance >= 0.05
                    and finger_count != 2
                ):

                    status = "INDEX / MOVE"

                    action = "Mouse Movement"

                    current_gesture = "MOVE"


            # =================================================
            # GESTURE CHANGE EFFECT
            # =================================================

            if current_gesture != last_gesture:

                if current_gesture == "OPEN":

                    create_effect(
                        "SCROLL",
                        camera_x,
                        camera_y,
                        10
                    )

                elif current_gesture == "FIST":

                    create_effect(
                        "STOP",
                        camera_x,
                        camera_y,
                        10
                    )

                last_gesture = current_gesture


            # =================================================
            # VIRTUAL CURSOR
            # =================================================

            # Outer tracking circle
            cv2.circle(
                frame,
                (camera_x, camera_y),
                22,
                (0, 255, 255),
                2
            )


            # Inner tracking circle
            cv2.circle(
                frame,
                (camera_x, camera_y),
                5,
                (0, 255, 255),
                -1
            )


            # =================================================
            # THUMB POINT
            # =================================================

            thumb_x = int(
                thumb.x * frame_width
            )

            thumb_y = int(
                thumb.y * frame_height
            )


            cv2.circle(
                frame,
                (thumb_x, thumb_y),
                8,
                (255, 0, 0),
                -1
            )


            # =================================================
            # PINCH CONNECTION LINE
            # =================================================

            cv2.line(
                frame,
                (camera_x, camera_y),
                (thumb_x, thumb_y),
                (255, 255, 0),
                2
            )


            # =================================================
            # TRACKING LABEL
            # =================================================

            cv2.putText(
                frame,
                "TRACKING",
                (
                    camera_x + 25,
                    camera_y
                ),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.45,
                (0, 255, 255),
                1
            )


    else:

        last_gesture = ""


    # =========================================================
    # VISUAL EFFECT
    # =========================================================

    if effect_timer > 0:

        radius = 20 + (
            15 - effect_timer
        ) * 3


        # Expanding ring
        cv2.circle(
            frame,
            (effect_x, effect_y),
            radius,
            (0, 255, 255),
            3
        )


        # Center point
        cv2.circle(
            frame,
            (effect_x, effect_y),
            8,
            (0, 255, 255),
            -1
        )


        # Effect text
        cv2.putText(
            frame,
            effect_text,
            (
                max(10, effect_x - 70),
                max(30, effect_y - 35)
            ),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 255),
            2
        )


        effect_timer -= 1


    # =========================================================
    # HUD BACKGROUND
    # =========================================================

    overlay = frame.copy()


    # Main dashboard
    cv2.rectangle(
        overlay,
        (10, 10),
        (520, 285),
        (20, 20, 20),
        -1
    )


    # Bottom status bar
    cv2.rectangle(
        overlay,
        (10, frame_height - 55),
        (520, frame_height - 10),
        (20, 20, 20),
        -1
    )


    # Transparent blend
    frame = cv2.addWeighted(
        overlay,
        0.78,
        frame,
        0.22,
        0
    )


    # =========================================================
    # DASHBOARD BORDER
    # =========================================================

    cv2.rectangle(
        frame,
        (10, 10),
        (520, 285),
        (0, 255, 255),
        1
    )


    # =========================================================
    # TITLE
    # =========================================================

    cv2.putText(
        frame,
        "GESTURE CONTROL SYSTEM",
        (30, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.72,
        (0, 255, 255),
        2
    )


    # =========================================================
    # SYSTEM STATUS
    # =========================================================

    cv2.putText(
        frame,
        "SYSTEM: ACTIVE",
        (30, 68),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.48,
        (0, 255, 0),
        1
    )


    # =========================================================
    # TRACKING STATUS
    # =========================================================

    if tracking_active:

        tracking_text = "HAND TRACKING: ACTIVE"

    else:

        tracking_text = "HAND TRACKING: SEARCHING"


    cv2.putText(
        frame,
        tracking_text,
        (250, 68),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.48,
        (0, 255, 0),
        1
    )


    # =========================================================
    # SEPARATOR
    # =========================================================

    cv2.line(
        frame,
        (30, 82),
        (500, 82),
        (100, 100, 100),
        1
    )


    # =========================================================
    # CURRENT GESTURE
    # =========================================================

    cv2.putText(
        frame,
        "GESTURE",
        (30, 110),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45,
        (160, 160, 160),
        1
    )


    cv2.putText(
        frame,
        status,
        (140, 110),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.62,
        (0, 255, 255),
        2
    )


    # =========================================================
    # FINGER COUNT
    # =========================================================

    cv2.putText(
        frame,
        "FINGERS",
        (30, 140),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45,
        (160, 160, 160),
        1
    )


    cv2.putText(
        frame,
        str(finger_count),
        (140, 140),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.62,
        (255, 255, 255),
        2
    )


    # =========================================================
    # ACTION
    # =========================================================

    cv2.putText(
        frame,
        "ACTION",
        (30, 170),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45,
        (160, 160, 160),
        1
    )


    cv2.putText(
        frame,
        action,
        (140, 170),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (255, 255, 255),
        1
    )


    # =========================================================
    # FPS
    # =========================================================

    cv2.putText(
        frame,
        f"FPS: {fps}",
        (390, 170),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45,
        (0, 255, 0),
        1
    )


    # =========================================================
    # GESTURE GUIDE TITLE
    # =========================================================

    cv2.putText(
        frame,
        "GESTURE COMMANDS",
        (30, 200),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45,
        (160, 160, 160),
        1
    )


    # =========================================================
    # GESTURE GUIDE
    # =========================================================

    cv2.putText(
        frame,
        "INDEX  -> MOVE",
        (30, 225),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.42,
        (220, 220, 220),
        1
    )


    cv2.putText(
        frame,
        "PINCH  -> LEFT CLICK",
        (180, 225),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.42,
        (220, 220, 220),
        1
    )


    cv2.putText(
        frame,
        "2 FINGERS -> RIGHT CLICK",
        (30, 248),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.42,
        (220, 220, 220),
        1
    )


    cv2.putText(
        frame,
        "OPEN HAND -> SCROLL",
        (30, 270),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.42,
        (220, 220, 220),
        1
    )


    cv2.putText(
        frame,
        "FIST -> STOP",
        (300, 270),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.42,
        (220, 220, 220),
        1
    )


    # =========================================================
    # BOTTOM STATUS BAR
    # =========================================================

    cv2.rectangle(
        frame,
        (10, frame_height - 55),
        (520, frame_height - 10),
        (0, 255, 255),
        1
    )


    cv2.putText(
        frame,
        "AI HAND TRACKING",
        (25, frame_height - 28),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45,
        (0, 255, 255),
        1
    )


    cv2.putText(
        frame,
        "Q = EXIT",
        (400, frame_height - 28),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45,
        (200, 200, 200),
        1
    )


    # =========================================================
    # STARTUP MESSAGE
    # =========================================================

    if time.time() - startup_start < 3:

        startup_overlay = frame.copy()

        cv2.rectangle(
            startup_overlay,
            (frame_width // 2 - 260, frame_height // 2 - 80),
            (frame_width // 2 + 260, frame_height // 2 + 80),
            (15, 15, 15),
            -1
        )

        frame = cv2.addWeighted(
            startup_overlay,
            0.85,
            frame,
            0.15,
            0
        )

        cv2.putText(
            frame,
            "GESTURE CONTROL SYSTEM",
            (
                frame_width // 2 - 220,
                frame_height // 2 - 20
            ),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.75,
            (0, 255, 255),
            2
        )

        cv2.putText(
            frame,
            "SYSTEM INITIALIZING...",
            (
                frame_width // 2 - 170,
                frame_height // 2 + 25
            ),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (0, 255, 0),
            1
        )


    # =========================================================
    # SHOW WINDOW
    # =========================================================

    cv2.imshow(
        "Gesture Mouse Control",
        frame
    )


    # =========================================================
    # QUIT
    # =========================================================

    if cv2.waitKey(1) & 0xFF == ord("q"):

        break


# =========================================================
# CLEANUP
# =========================================================

camera.release()

cv2.destroyAllWindows()