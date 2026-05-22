import streamlit as st
import cv2
import mediapipe as mp
import numpy as np
import time
import pyautogui
import webbrowser

# ---------------- PAGE ----------------

st.set_page_config(
    page_title="Instagram AI Controller",
    layout="wide"
)

# ---------------- SESSION ----------------

if "blink_count" not in st.session_state:
    st.session_state.blink_count = 0

if "last_blink" not in st.session_state:
    st.session_state.last_blink = 0

if "last_scroll" not in st.session_state:
    st.session_state.last_scroll = 0

if "paused" not in st.session_state:
    st.session_state.paused = False

if "eyes_closed_start" not in st.session_state:
    st.session_state.eyes_closed_start = 0

# ---------------- CSS ----------------

st.markdown("""
<style>

html, body, [class*="css"] {
    background-color: black;
    color: white;
}

.main-title{
    text-align:center;
    font-size:55px;
    font-weight:bold;
    margin-top:20px;
}

.control-box{
    background:#111;
    padding:25px;
    border-radius:20px;
    margin-top:20px;
}

.big-text{
    font-size:22px;
    font-weight:bold;
}

</style>
""", unsafe_allow_html=True)

# ---------------- TITLE ----------------

st.markdown(
    """
    <div class="main-title">
        📱 Instagram AI Gesture Controller
    </div>
    """,
    unsafe_allow_html=True
)

# ---------------- LAYOUT ----------------

left, right = st.columns([2,1])

# ---------------- LEFT SIDE ----------------

with left:

    st.markdown("""
    ## 🚀 AI Accessibility Project

    Control real Instagram reels using:

    - 👀 Eye Tracking
    - 🤖 MediaPipe
    - 🎥 Webcam
    - 🖱️ PyAutoGUI
    - 🌐 Instagram Reels

    """)

    st.info("""
    Steps:
    1. Open Instagram Reels
    2. Login if needed
    3. Click on Instagram window once
    4. Start AI Control
    """)

    open_instagram = st.button("🌐 Open Instagram Reels")

    if open_instagram:

        webbrowser.open_new_tab(
            "https://www.instagram.com/reels/"
        )

        st.success("Instagram Reels Opened!")

# ---------------- RIGHT SIDE ----------------

with right:

    st.markdown("""
    <div class="control-box">

    <div class="big-text">
    👀 Gesture Controls
    </div>

    <br>

    - ❤️ Double Blink = Like Reel

    - 👆 Look Up = Next Reel

    - 👇 Look Down = Previous Reel

    - 😴 Close Eyes = Pause / Play

    </div>
    """, unsafe_allow_html=True)

    start = st.button("▶ Start AI Control")

    FRAME_WINDOW = st.image([])

    status = st.empty()

# ---------------- MEDIAPIPE ----------------

mp_face_mesh = mp.solutions.face_mesh

face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# ---------------- EAR FUNCTION ----------------

def calculate_ear(landmarks):

    p1 = np.array([landmarks[33].x, landmarks[33].y])
    p2 = np.array([landmarks[160].x, landmarks[160].y])
    p3 = np.array([landmarks[158].x, landmarks[158].y])
    p4 = np.array([landmarks[133].x, landmarks[133].y])
    p5 = np.array([landmarks[153].x, landmarks[153].y])
    p6 = np.array([landmarks[144].x, landmarks[144].y])

    vertical1 = np.linalg.norm(p2 - p5)
    vertical2 = np.linalg.norm(p3 - p6)

    horizontal = np.linalg.norm(p1 - p4)

    ear = (vertical1 + vertical2) / (2 * horizontal)

    return ear

# ---------------- START CAMERA ----------------

if start:

    camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    blink_threshold = 0.38

    eye_closed = False

    status.success("AI Control Started!")

    while camera.isOpened():

        success, frame = camera.read()

        if not success:
            st.error("Camera not working")
            break

        frame = cv2.flip(frame, 1)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        results = face_mesh.process(rgb)

        current_time = time.time()

        if results.multi_face_landmarks:

            landmarks = results.multi_face_landmarks[0].landmark

            ear = calculate_ear(landmarks)

            # ---------------- HEAD POSITION ----------------

            nose_y = landmarks[1].y
            forehead_y = landmarks[10].y

            head_ratio = nose_y - forehead_y

            # ---------------- SHOW EAR ----------------

            cv2.putText(
                frame,
                f"EAR: {ear:.2f}",
                (20,50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0,255,0),
                2
            )

            # ---------------- DOUBLE BLINK ----------------

            if ear < blink_threshold and not eye_closed:

                eye_closed = True

                if current_time - st.session_state.last_blink < 1:

                    st.session_state.blink_count += 1

                else:

                    st.session_state.blink_count = 1

                st.session_state.last_blink = current_time

                status.info(
                    f"Blink {st.session_state.blink_count}/2"
                )

            elif ear >= blink_threshold:

                eye_closed = False

            # ---------------- LIKE REEL ----------------

            if st.session_state.blink_count >= 2:

                pyautogui.press("l")

                status.success("❤️ Reel Liked")

                st.session_state.blink_count = 0

                time.sleep(1)

            # ---------------- EYES CLOSED ----------------

            if ear < 0.20:

                if st.session_state.eyes_closed_start == 0:

                    st.session_state.eyes_closed_start = current_time

                elif (
                    current_time -
                    st.session_state.eyes_closed_start
                ) > 1.5:

                    pyautogui.press("space")

                    st.session_state.paused = (
                        not st.session_state.paused
                    )

                    if st.session_state.paused:

                        status.warning("⏸️ Reel Paused")

                    else:

                        status.success("▶️ Reel Playing")

                    st.session_state.eyes_closed_start = 0

                    time.sleep(1)

            else:

                st.session_state.eyes_closed_start = 0

            # ---------------- NEXT REEL ----------------

            if (
                head_ratio < 0.14 and
                current_time - st.session_state.last_scroll > 2
            ):

                pyautogui.press("down")

                status.success("⬇ Next Reel")

                st.session_state.last_scroll = current_time

                time.sleep(1)

            # ---------------- PREVIOUS REEL ----------------

            elif (
                head_ratio > 0.20 and
                current_time - st.session_state.last_scroll > 2
            ):

                pyautogui.press("up")

                status.success("⬆ Previous Reel")

                st.session_state.last_scroll = current_time

                time.sleep(1)

        FRAME_WINDOW.image(
            cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        )

    camera.release()