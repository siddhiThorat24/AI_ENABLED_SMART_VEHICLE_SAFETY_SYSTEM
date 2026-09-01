import cv2
import tensorflow as tf
import numpy as np
import time
from collections import deque

# ============================================================
# Configuration
# ============================================================

MODEL_PATH = "models/drowsiness_best.keras"
IMG_SIZE = (96, 96)

# Number of recent predictions used for PERCLOS
WINDOW_SECONDS = 10

# Drowsiness threshold
PERCLOS_THRESHOLD = 0.40

# Minimum consecutive closed-eye time for additional confirmation
CLOSED_TIME_THRESHOLD = 2.0

# ============================================================
# Load trained model
# ============================================================

print("Loading drowsiness model...")

model = tf.keras.models.load_model(MODEL_PATH)

print("Model loaded successfully.")
print("Starting webcam...")

# ============================================================
# Load OpenCV Haar Cascade
# ============================================================

face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

eye_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_eye.xml"
)

if face_cascade.empty():
    print("ERROR: Face cascade could not be loaded.")
    exit()

if eye_cascade.empty():
    print("ERROR: Eye cascade could not be loaded.")
    exit()

# ============================================================
# Start webcam
# ============================================================

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("ERROR: Could not open webcam.")
    exit()

# Optional webcam resolution
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# ============================================================
# Variables for PERCLOS
# ============================================================

eye_history = deque()

closed_start_time = None

last_state = "Unknown"

# ============================================================
# Main loop
# ============================================================

while True:

    ret, frame = cap.read()

    if not ret:
        print("ERROR: Could not read frame.")
        break

    # Mirror the webcam
    frame = cv2.flip(frame, 1)

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # --------------------------------------------------------
    # Detect face
    # --------------------------------------------------------

    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(100, 100)
    )

    current_time = time.time()

    eye_state = "No eyes detected"

    # --------------------------------------------------------
    # Process detected face
    # --------------------------------------------------------

    if len(faces) > 0:

        # Use largest face
        face = max(faces, key=lambda r: r[2] * r[3])

        x, y, w, h = face

        # Draw face rectangle
        cv2.rectangle(
            frame,
            (x, y),
            (x + w, y + h),
            (255, 255, 255),
            2
        )

        # Face ROI
        roi_gray = gray[y:y + h, x:x + w]
        roi_color = frame[y:y + h, x:x + w]

        # ----------------------------------------------------
        # Detect eyes
        # ----------------------------------------------------

        eyes = eye_cascade.detectMultiScale(
            roi_gray,
            scaleFactor=1.1,
            minNeighbors=6,
            minSize=(25, 25)
        )

        # Sort eyes from left to right
        eyes = sorted(
            eyes,
            key=lambda e: e[2] * e[3],
            reverse=True
        )

        # Use at most two eyes
        eyes = eyes[:2]

        predictions = []

        # ----------------------------------------------------
        # Predict each eye
        # ----------------------------------------------------

        for (ex, ey, ew, eh) in eyes:

            eye_img = roi_color[
                ey:ey + eh,
                ex:ex + ew
            ]

            if eye_img.size == 0:
                continue

            # Resize
            eye_img = cv2.resize(
                eye_img,
                IMG_SIZE
            )

            # OpenCV BGR -> RGB
            eye_img = cv2.cvtColor(
                eye_img,
                cv2.COLOR_BGR2RGB
            )

            # IMPORTANT:
            # preprocess_input is already inside the trained model.
            #
            # Therefore DO NOT call:
            # tf.keras.applications.mobilenet_v2.preprocess_input()
            #
            # here.

            eye_input = eye_img.astype(np.float32)

            # Add batch dimension
            eye_input = np.expand_dims(
                eye_input,
                axis=0
            )

            # Model prediction
            prediction = model.predict(
                eye_input,
                verbose=0
            )[0][0]

            # Your training folders were:
            #
            # 0 = Close-Eyes
            # 1 = Open-Eyes
            #
            # Therefore:
            # prediction >= 0.5 -> Open
            # prediction < 0.5  -> Closed

            if prediction >= 0.5:
                state = "OPEN"
                confidence = prediction
            else:
                state = "CLOSED"
                confidence = 1.0 - prediction

            predictions.append(state)

            # Draw eye rectangle
            cv2.rectangle(
                roi_color,
                (ex, ey),
                (ex + ew, ey + eh),
                (0, 255, 0) if state == "OPEN" else (0, 0, 255),
                2
            )

            # Display prediction
            cv2.putText(
                frame,
                f"{state} {confidence * 100:.1f}%",
                (x + ex, y + ey - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 255, 0) if state == "OPEN" else (0, 0, 255),
                2
            )

        # ----------------------------------------------------
        # Determine overall eye state
        # ----------------------------------------------------

        if len(predictions) > 0:

            # If any detected eye is open,
            # consider driver eyes open.
            if "OPEN" in predictions:
                eye_state = "OPEN"
            else:
                eye_state = "CLOSED"

    # ========================================================
    # PERCLOS calculation
    # ========================================================

    if eye_state in ["OPEN", "CLOSED"]:

        eye_history.append(
            (current_time, eye_state)
        )

    # Remove observations older than WINDOW_SECONDS

    while (
        eye_history
        and current_time - eye_history[0][0] > WINDOW_SECONDS
    ):
        eye_history.popleft()

    # Calculate PERCLOS

    if len(eye_history) > 0:

        closed_count = sum(
            1
            for _, state in eye_history
            if state == "CLOSED"
        )

        total_count = len(eye_history)

        perclos = closed_count / total_count

    else:

        perclos = 0.0

    # ========================================================
    # Consecutive closed-eye duration
    # ========================================================

    if eye_state == "CLOSED":

        if closed_start_time is None:
            closed_start_time = current_time

        closed_duration = (
            current_time - closed_start_time
        )

    else:

        closed_start_time = None
        closed_duration = 0.0

    # ========================================================
    # Drowsiness decision
    # ========================================================

    drowsy = (
        perclos >= PERCLOS_THRESHOLD
        and closed_duration >= CLOSED_TIME_THRESHOLD
    )

    # ========================================================
    # Display information
    # ========================================================

    cv2.putText(
        frame,
        f"Eye State: {eye_state}",
        (20, 35),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 255, 255),
        2
    )

    cv2.putText(
        frame,
        f"PERCLOS: {perclos * 100:.1f}%",
        (20, 70),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 255, 255),
        2
    )

    cv2.putText(
        frame,
        f"Closed Time: {closed_duration:.1f}s",
        (20, 105),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    # --------------------------------------------------------
    # Drowsiness status
    # --------------------------------------------------------

    if drowsy:

        cv2.putText(
            frame,
            "DROWSINESS DETECTED!",
            (20, 150),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (0, 0, 255),
            3
        )

    else:

        cv2.putText(
            frame,
            "ALERT",
            (20, 150),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (0, 255, 0),
            3
        )

    # ========================================================
    # Show webcam
    # ========================================================

    cv2.imshow(
        "AI Smart Vehicle - Drowsiness Detection",
        frame
    )

    # Press Q to quit
    key = cv2.waitKey(1) & 0xFF

    if key == ord("q"):
        break

# ============================================================
# Cleanup
# ============================================================

cap.release()
cv2.destroyAllWindows()

print("Webcam closed.")