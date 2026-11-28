
import os
import cv2
import time
import base64
import random
import requests

# =========================================================
# CONFIGURATION
# =========================================================

CAMERA_URL = "http://192.168.13.82:8080/video"

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

API_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"

PREFERRED_MODEL = "gemini-3.8-flash"

ESP32 is not configured here. This file only handles the camera and Gemini.

FACE_STABILITY_TIME = 1.5
ROAST_COOLDOWN = 20

MAX_CAMERA_ERRORS = 5
CAMERA_RECONNECT_DELAY = 2

GEMINI_CONNECT_TIMEOUT = 5
GEMINI_READ_TIMEOUT = 18
GEMINI_RETRIES = 1

IMAGE_SIZE = (384, 384)
JPEG_QUALITY = 75

# =========================================================
# SESSION
# =========================================================

session = requests.Session()

# =========================================================
# FACE DETECTOR
# =========================================================

cascade_path = os.path.join(
    cv2.data.haarcascades,
    "haarcascade_frontalface_default.xml"
)

face_cascade = cv2.CascadeClassifier(cascade_path)

if face_cascade.empty():
    raise RuntimeError("Could not load OpenCV face detector.")

# =========================================================
# FALLBACK ROASTS
# =========================================================

FALLBACK_ROASTS = [
    "Bro, nee vannappo ente dustbin sensor polum resignation koduthu.",
    "Aliya, ninte confidence kandittu WiFi vare disconnect aayi.",
    "Nee oru loading screen pole aanu. Result onnum varunnilla.",
    "Bro, ninte presence kandittu njan automatic shutdown aakan nokki.",
    "Ente waste capacity theernnilla, pakshe ninte potential theernnu.",
    "Nee ingane nadannal Google Maps polum route recalculate cheyyum.",
    "Aliya, life-il update vannittundo? Atho still beta version aano?",
    "Bro, ninte plan kettappo calendar thanne leave eduthu.",
    "Ninne kandappo recycle bin polum paranju, ithu ente category alla.",
    "Nee oru software update pole aanu. Ellarum postpone cheyyunnu.",
    "Ente lid open aakum, pakshe ninte opportunities close aakunnu.",
    "Bro, nee oru walking error message aanu.",
    "Ninte attitude kandittu njan premium dustbin aakan decide cheythu.",
    "Aliya, ithrem confidence evide ninnanu? Return policy undo?",
    "Ninne kandittu njan waste segregate cheyyunnath nirthi. Ellam same category."
]


def fallback_roast():
    return random.choice(FALLBACK_ROASTS)


# =========================================================
# GEMINI MODEL DISCOVERY
# =========================================================

def get_available_models():

    if not GEMINI_API_KEY:
        print("GEMINI_API_KEY is missing.")
        return []

    url = f"{API_BASE_URL}/models"

    headers = {
        "x-goog-api-key": GEMINI_API_KEY
    }

    try:
        response = session.get(
            url,
            headers=headers,
            timeout=(5, 12)
        )

        response.raise_for_status()

        data = response.json()

        available = []

        for model in data.get("models", []):

            name = model.get("name", "")
            methods = model.get("supportedGenerationMethods", [])

            if "generateContent" not in methods:
                continue

            name = name.replace("models/", "")

            # Only use Flash models.
            if "flash" not in name.lower():
                continue

            # The API previously reported that this model
            # was unavailable to new users.
            if name == "gemini-2.5-flash":
                continue

            available.append(name)

        # Prioritize the model requested by the API error.
        available.sort(
            key=lambda name: (
                name != PREFERRED_MODEL,
                name
            )
        )

        # Avoid trying too many models and delaying speech.
        available = available[:3]

        print("\nAvailable Gemini Flash models:")

        for model in available:
            print(" -", model)

        return available

    except requests.exceptions.Timeout:
        print("Gemini model discovery timed out.")

    except requests.exceptions.RequestException as e:
        print("Gemini model discovery failed:", e)

    except Exception as e:
        print("Model discovery error:", e)

    # If discovery fails, still try the requested model.
    return [PREFERRED_MODEL]


# =========================================================
# GEMINI PROMPT
# =========================================================

ROAST_PROMPT = """
You are Trash_Talker, a hilarious and savage talking dustbin.

Look at the person in the image and create ONE short roast.

PERSONALITY:
- Extremely funny, chaotic, sarcastic and confident.
- Speak naturally like a funny Malayali friend.
- Use Manglish (Malayalam written in English letters) mixed
  naturally with English.
- Make it sound like actual casual conversation.
- Be creative. Avoid repetitive jokes.

ROASTING STYLE:
- Roast visible appearance, facial expression, pose,
  clothing or other visible details when appropriate.
- You can also use relatable jokes about college,
  assignments, exams, procrastination, attitude,
  technology, daily life and absurd situations.
- You are allowed to make exaggerated fictional jokes,
  but do not present invented personal information as fact.
- Do not make every roast about appearance.
- Do not mention that you are an AI.
- Do not describe the image.
- Do not give explanations or introductions.
- Do not use formal Malayalam.
- Avoid serious or hateful insults.

OUTPUT:
Return only ONE short roast.
Maximum 2 sentences.
Make it genuinely funny.
"""


# =========================================================
# GEMINI REQUEST
# =========================================================

def generate_roast(face_image, model_name):

    try:

        resized = cv2.resize(
            face_image,
            IMAGE_SIZE,
            interpolation=cv2.INTER_AREA
        )

        success, encoded_image = cv2.imencode(
            ".jpg",
            resized,
            [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY]
        )

        if not success:
            print("Image encoding failed.")
            return None

        image_base64 = base64.b64encode(
            encoded_image.tobytes()
        ).decode("utf-8")

        url = (
            f"{API_BASE_URL}/models/"
            f"{model_name}:generateContent"
        )

        headers = {
            "x-goog-api-key": GEMINI_API_KEY,
            "Content-Type": "application/json"
        }

        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": ROAST_PROMPT
                        },
                        {
                            "inline_data": {
                                "mime_type": "image/jpeg",
                                "data": image_base64
                            }
                        }
                    ]
                }
            ],
            "generationConfig": {
                "temperature": 1.2,
                "maxOutputTokens": 100
            }
        }

        for attempt in range(GEMINI_RETRIES + 1):

            try:

                print(f"Trying Gemini model: {model_name}")

                response = session.post(
                    url,
                    headers=headers,
                    json=payload,
                    timeout=(
                        GEMINI_CONNECT_TIMEOUT,
                        GEMINI_READ_TIMEOUT
                    )
                )

                if response.status_code in (
                    408, 429, 500, 502, 503, 504
                ):

                    print(
                        f"Temporary Gemini error: "
                        f"{response.status_code}"
                    )

                    if attempt < GEMINI_RETRIES:
                        time.sleep(2)
                        continue

                    return None

                if not response.ok:

                    print(
                        "Gemini API error:",
                        response.status_code,
                        response.text[:1000]
                    )

                    return None

                data = response.json()

                candidates = data.get("candidates", [])

                if not candidates:
                    print("Gemini returned no candidates.")
                    return None

                parts = (
                    candidates[0]
                    .get("content", {})
                    .get("parts", [])
                )

                roast = " ".join(
                    part.get("text", "")
                    for part in parts
                    if part.get("text")
                ).strip()

                if not roast:
                    print("Gemini returned empty text.")
                    return None

                return roast

            except requests.exceptions.Timeout:

                print(
                    f"Gemini timed out on attempt "
                    f"{attempt + 1}."
                )

                if attempt < GEMINI_RETRIES:
                    time.sleep(2)

            except requests.exceptions.RequestException as e:

                print("Gemini connection error:", e)

                if attempt < GEMINI_RETRIES:
                    time.sleep(2)

            except Exception as e:

                print("Gemini response error:", e)
                return None

        return None

    except Exception as e:

        print("Roast generation error:", e)
        return None


# =========================================================
# ROAST WITH AUTOMATIC MODEL FALLBACK
# =========================================================

def get_roast(face_image):

    if not GEMINI_API_KEY:
        print("No Gemini API key. Using fallback roast.")
        return fallback_roast()

    models = get_available_models()

    if not models:
        print("No available Gemini models.")
        return fallback_roast()

    for model in models:

        print(f"\nAnalyzing the victim...")
        print("Gemini model:", model)

        roast = generate_roast(
            face_image,
            model
        )

        if roast:
            print("\nROAST:", roast)
            return roast

        print(f"Model {model} failed. Trying next model...")

    print("All Gemini models failed.")
    print("Using fallback roast.")

    return fallback_roast()


# =========================================================
# FACE DETECTION
# =========================================================

def detect_faces(frame):

    gray = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2GRAY
    )

    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.2,
        minNeighbors=5,
        minSize=(70, 70)
    )

    return faces


def extract_face(frame, face):

    x, y, w, h = face

    padding = int(w * 0.15)

    x1 = max(0, x - padding)
    y1 = max(0, y - padding)

    x2 = min(frame.shape[1], x + w + padding)
    y2 = min(frame.shape[0], y + h + padding)

    face_image = frame[y1:y2, x1:x2]

    if face_image.size == 0:
        return None

    return face_image.copy()


# =========================================================
# CAMERA CONNECTION
# =========================================================

def connect_camera():

    print("\nConnecting to camera...")

    cap = cv2.VideoCapture(
        CAMERA_URL,
        cv2.CAP_FFMPEG
    )

    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    for attempt in range(10):

        if not cap.isOpened():
            break

        success, frame = cap.read()

        if success and frame is not None:
            print("Camera connected.")
            return cap

        time.sleep(0.5)

    cap.release()

    print("Could not connect to camera.")
    return None


# =========================================================
# MAIN CAMERA LOOP
# =========================================================

def run_camera(on_roast):

    print("\n====================================")
    print("       TRASH_TALKER CAMERA")
    print("====================================")

    if not GEMINI_API_KEY:
        print("WARNING: GEMINI_API_KEY is not configured.")

    cap = None

    face_start_time = None
    last_roast_time = 0

    face_present = False
    already_roasted = False

    camera_errors = 0

    try:

        while True:

            # Connect or reconnect camera.
            if cap is None:

                cap = connect_camera()

                if cap is None:
                    print(
                        f"Retrying camera in "
                        f"{CAMERA_RECONNECT_DELAY} seconds..."
                    )

                    time.sleep(CAMERA_RECONNECT_DELAY)
                    continue

                camera_errors = 0
                face_start_time = None
                face_present = False
                already_roasted = False

            success, frame = cap.read()

            if not success or frame is None:

                camera_errors += 1

                print(
                    f"Camera frame error "
                    f"({camera_errors}/{MAX_CAMERA_ERRORS})"
                )

                if camera_errors >= MAX_CAMERA_ERRORS:

                    print("Camera stream lost. Reconnecting...")

                    cap.release()
                    cap = None

                    time.sleep(CAMERA_RECONNECT_DELAY)

                continue

            camera_errors = 0

            faces = detect_faces(frame)

            current_time = time.time()

            if len(faces) > 0:

                # Select the largest detected face.
                face = max(
                    faces,
                    key=lambda item: item[2] * item[3]
                )

                x, y, w, h = face

                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + w, y + h),
                    (0, 255, 0),
                    2
                )

                cv2.putText(
                    frame,
                    "VICTIM DETECTED",
                    (x, max(25, y - 10)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2
                )

                if not face_present:

                    print("Face detected!")

                    face_start_time = current_time
                    face_present = True

                elapsed = (
                    current_time - face_start_time
                    if face_start_time is not None
                    else 0
                )

                cooldown_complete = (
                    current_time - last_roast_time
                    >= ROAST_COOLDOWN
                )

                if (
                    elapsed >= FACE_STABILITY_TIME
                    and not already_roasted
                    and cooldown_complete
                ):

                    already_roasted = True
                    last_roast_time = current_time

                    face_image = extract_face(
                        frame,
                        face
                    )

                    if face_image is not None:

                        roast = get_roast(face_image)

                        if roast:

                            try:
                                on_roast(roast)

                            except Exception as e:
                                print(
                                    "Speech callback error:",
                                    e
                                )

            else:

                # Rearm only after the face disappears.
                if face_present:

                    face_present = False
                    face_start_time = None
                    already_roasted = False

            cv2.imshow(
                "TRASH_TALKER",
                frame
            )

            key = cv2.waitKey(1) & 0xFF

            if key == ord("q"):
                print("Stopping camera...")
                break

    except KeyboardInterrupt:

        print("\nCamera stopped by user.")

    except Exception as e:

        print("Camera loop error:", e)

    finally:

        if cap is not None:
            cap.release()

        cv2.destroyAllWindows()
        session.close()

        print("Camera system shut down.")


# =========================================================
# STANDALONE TEST
# =========================================================

if __name__ == "__main__":

    def test_roast(text):
        print("\nDUSTBIN:", text)

    run_camera(test_roast)
