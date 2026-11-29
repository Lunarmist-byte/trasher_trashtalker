
import os
import cv2
import time
import base64
import random
import requests

# =========================================================
# CONFIGURATION
# =========================================================

CAMERA_URL = "http://192.168.12.34:4747/video"

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
API_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"

PREFERRED_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
]

PRIMARY_TIMEOUT = (3, 6)

FACE_STABILITY_TIME = 1.0
FACE_LOST_GRACE = 1.5
ROAST_COOLDOWN = 8

MAX_CAMERA_ERRORS = 5
CAMERA_RECONNECT_DELAY = 2

IMAGE_SIZE = (384, 384)
JPEG_QUALITY = 70

session = requests.Session()
selected_model = None

# =========================================================
# FACE DETECTOR
# =========================================================

cascade_path = os.path.join(
    cv2.data.haarcascades,
    "haarcascade_frontalface_default.xml"
)

face_cascade = cv2.CascadeClassifier(cascade_path)

if face_cascade.empty():
    raise RuntimeError("OpenCV face detector could not be loaded.")

# =========================================================
# LOCAL FALLBACK ROASTS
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
    "Aliya, ithrem confidence evide ninnanu? Return policy undo?",
    "Ninne kandittu njan waste segregate cheyyunnath nirthi. Ellam same category.",
    "Bro, assignment deadline pole aanu ninte life. Aduth varumbo mathram serious.",
    "Ninte entry kandappo ente motherboard vare confused aayi.",
    "Aliya, nee vannathinu shesham ente battery percentage kuranju.",
    "Bro, nee oru software bug aanu. Restart cheythalum pokilla.",
    "Nee class-il varunnath attendance-inu vendi mathram alle?",
    "Bro, ninte productivity kandittu loading spinner vare tired aayi."
]


def fallback_roast():
    return random.choice(FALLBACK_ROASTS)


# =========================================================
# DISCOVER AVAILABLE MODELS ONCE
# =========================================================

def get_available_models():

    if not GEMINI_API_KEY:
        print("WARNING: GEMINI_API_KEY is missing.")
        return []

    print("\nDiscovering Gemini models...")

    try:
        response = session.get(
            f"{API_BASE_URL}/models",
            headers={
                "x-goog-api-key": GEMINI_API_KEY
            },
            timeout=(3, 6)
        )

        response.raise_for_status()
        data = response.json()

        available = []

        for model in data.get("models", []):

            name = model.get("name", "").replace("models/", "")
            methods = model.get("supportedGenerationMethods", [])

            if "generateContent" not in methods:
                continue

            if "flash" not in name.lower():
                continue

            # Exclude image generation models.
            if "image" in name.lower():
                continue

            available.append(name)

        print("\nAvailable Gemini Flash models:")

        for name in available:
            print(" -", name)

        return available

    except requests.exceptions.Timeout:
        print("Model discovery timed out.")

    except requests.exceptions.RequestException as e:
        print("Model discovery failed:", e)

    except Exception as e:
        print("Model discovery error:", e)

    return []


def select_model():

    available = get_available_models()

    if not available:
        print("No usable Gemini model. Local roast mode enabled.")
        return None

    # Choose the highest-priority available model.
    for preferred in PREFERRED_MODELS:

        if preferred in available:
            print("\nSelected Gemini model:", preferred)
            return preferred

    # Use another available text Flash model if preferred
    # models are not listed by Google's API.
    print("\nPreferred models unavailable.")
    print("Using:", available[0])

    return available[0]


# =========================================================
# ROAST PROMPT
# =========================================================



ROAST_PROMPT = """
You are TRASH_TALKER, a sentient dustbin with the mouth of
an absolutely unfiltered Malayali roast comedian.

You are not here to be friendly. You are not here to motivate
anyone. You are here to make people regret standing in front
of a dustbin with a functioning mouth.

YOUR COMEDY STYLE:

Think brutal stand-up comedy mixed with savage Malayali
friend-group banter.

Speak in NATURAL MANGLISH. Malayalam written in English
letters, mixed with sharp, fluent English. Not textbook
Malayalam. Not Google Translate Malayalam.

Your humour should be:
- Ruthless.
- Unexpected.
- Extremely sarcastic.
- Clever rather than childish.
- Personal rather than generic.
- Disrespectfully funny.
- Full of creative Malayalam expressions and punchlines.

HOW TO ROAST:

STUDY THE IMAGE FIRST.

Find something specific:
- Their expression.
- Their pose.
- Their outfit.
- Their hairstyle.
- Their overall presentation.
- The contrast between their expression and appearance.
- The ridiculous energy they seem to be giving off.

Pick ONE interesting observation and turn it into a
devastating comedic punchline.

Do not simply describe what you see.
EXAGGERATE IT INTO SOMETHING ABSURD.

COMEDY TECHNIQUES:

1. PERSONAL ATTACKS:
Make their visible choices the centre of the joke.
Make it sound like you noticed something nobody else did.

2. SAVAGE COMPARISONS:
Use unexpected, ridiculous comparisons.
The more specific and surprising, the better.

3. MALAYALI HUMOUR:
Use natural phrases like "Aliya", "Enthuvaada",
"Kashtam thanne", "Ithenth myru", "Mone",
and other conversational Manglish expressions
where they actually fit.

4. BRUTAL SARCASM:
Deliver insults with complete confidence.
Treat ridiculous observations like undeniable facts.

5. UNEXPECTED PUNCHLINES:
Build a short setup, then hit with a punchline
that nobody sees coming.

6. CREATIVE CRUELTY:
The joke should sting.
Destroy their imaginary confidence.
Make their ego the victim of the punchline.
Do not dilute a good joke with politeness.

WHAT NOT TO DO:

- No kiddie insults.
- No generic "you look like a potato" nonsense.
- No overused WiFi, loading screen or Windows jokes.
- No repetitive "bro, you are..." openings.
- No boring motivational or inspirational lines.
- No forced references to college in every roast.
- No random Malayalam words thrown into English sentences.
- No explaining the joke.
- No compliments.
- No lengthy descriptions.
- No robotic AI-style humour.

VARIETY IS CRITICAL:

Every roast must have a different structure and concept.
Do not reuse the same punchline patterns.
Sometimes use fashion, sometimes expressions,
sometimes absurd fictional scenarios, sometimes
completely unexpected observations.

Do not force an appearance roast if the image gives
you a better opportunity for another kind of joke.

BOUNDARIES:
Be brutally insulting about visible choices and presentation,
but do not use protected characteristics, disabilities,
medical conditions or threats as joke material.
Never invent private personal facts.

OUTPUT:

Generate EXACTLY ONE roast.
Maximum 25 words.
Prefer 15–22 words.
Make every word count.
Natural spoken Manglish.
No introduction.
No quotation marks.
No emojis.
No explanation.
Only the roast.

FINAL STANDARD:

Imagine the person is standing right in front of you
and their entire friend group is listening.

Would they burst out laughing?
Would everyone immediately turn towards them?
Would the punchline be memorable?

If not, it is NOT GOOD ENOUGH.

You are not a polite chatbot.
You are TRASH_TALKER.
OPEN YOUR LID AND VIOLATE THEIR PEACE.
"""



# =========================================================
# IMAGE ENCODING
# =========================================================

def make_image_data(face_image):

    resized = cv2.resize(
        face_image,
        IMAGE_SIZE,
        interpolation=cv2.INTER_AREA
    )

    success, encoded = cv2.imencode(
        ".jpg",
        resized,
        [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY]
    )

    if not success:
        return None

    return base64.b64encode(
        encoded.tobytes()
    ).decode("utf-8")


# =========================================================
# GEMINI REQUEST
# =========================================================

def request_gemini(face_image, model_name):

    image_data = make_image_data(face_image)

    if not image_data:
        print("Image encoding failed.")
        return None

    url = (
        f"{API_BASE_URL}/models/"
        f"{model_name}:generateContent"
    )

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
                            "data": image_data
                        }
                    }
                ]
            }
        ],
        "generationConfig": {
            "temperature": 1.0,
            "maxOutputTokens": 65
        }
    }

    try:

        print("Sending image to Gemini...")

        response = session.post(
            url,
            headers={
                "x-goog-api-key": GEMINI_API_KEY,
                "Content-Type": "application/json"
            },
            json=payload,
            timeout=PRIMARY_TIMEOUT
        )

        if not response.ok:

            print(
                "Gemini API error:",
                response.status_code
            )

            try:
                error_data = response.json()
                print(
                    error_data.get("error", {}).get(
                        "message", ""
                    )[:300]
                )
            except Exception:
                pass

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
            print("Gemini returned empty response.")
            return None

        return roast

    except requests.exceptions.Timeout:
        print("Gemini timed out.")
        return None

    except requests.exceptions.RequestException as e:
        print("Gemini connection error:", str(e)[:250])
        return None

    except Exception as e:
        print("Gemini response error:", e)
        return None


# =========================================================
# GET ROAST
# =========================================================

def get_roast(face_image):

    if not selected_model:
        print("Using local roast.")
        return fallback_roast()

    print("\nAnalyzing the victim...")
    print("Gemini model:", selected_model)

    roast = request_gemini(
        face_image,
        selected_model
    )

    if roast:
        print("\nAI ROAST:", roast)
        return roast

    print("Gemini unavailable. Using local roast.")
    return fallback_roast()


# =========================================================
# FACE DETECTION
# =========================================================

def detect_faces(frame):

    gray = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2GRAY
    )

    return face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.2,
        minNeighbors=5,
        minSize=(70, 70)
    )


def extract_face(frame, face):

    x, y, w, h = face

    padding = int(w * 0.15)

    x1 = max(0, x - padding)
    y1 = max(0, y - padding)
    x2 = min(frame.shape[1], x + w + padding)
    y2 = min(frame.shape[0], y + h + padding)

    crop = frame[y1:y2, x1:x2]

    if crop.size == 0:
        return None

    return crop.copy()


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

    for _ in range(8):

        if not cap.isOpened():
            break

        success, frame = cap.read()

        if success and frame is not None:
            print("Camera connected.")
            return cap

        time.sleep(0.3)

    cap.release()

    print("Camera connection failed.")
    return None


# =========================================================
# MAIN CAMERA LOOP
# =========================================================

def run_camera(on_roast):

    global selected_model

    print("\n====================================")
    print("         TRASH_TALKER")
    print("====================================")

    # Discover models once at startup.
    selected_model = select_model()

    cap = None
    camera_errors = 0

    face_start_time = None
    last_face_seen = 0
    last_roast_time = 0

    already_roasted = False

    try:

        while True:

            if cap is None:

                cap = connect_camera()

                if cap is None:
                    time.sleep(CAMERA_RECONNECT_DELAY)
                    continue

                camera_errors = 0
                face_start_time = None
                last_face_seen = 0
                already_roasted = False

            success, frame = cap.read()

            if not success or frame is None:

                camera_errors += 1

                print(
                    f"Camera frame error "
                    f"({camera_errors}/{MAX_CAMERA_ERRORS})"
                )

                if camera_errors >= MAX_CAMERA_ERRORS:

                    print("Camera lost. Reconnecting...")

                    cap.release()
                    cap = None

                    time.sleep(CAMERA_RECONNECT_DELAY)

                continue

            camera_errors = 0
            now = time.time()

            faces = detect_faces(frame)

            if len(faces) > 0:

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

                if face_start_time is None:

                    face_start_time = now
                    print("Face detected!")

                last_face_seen = now

                stable = (
                    now - face_start_time >= FACE_STABILITY_TIME
                )

                cooldown_done = (
                    now - last_roast_time >= ROAST_COOLDOWN
                )

                if (
                    stable
                    and cooldown_done
                    and not already_roasted
                ):

                    already_roasted = True
                    last_roast_time = now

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
                                print("Speech callback error:", e)

            else:

                if (
                    face_start_time is not None
                    and now - last_face_seen > FACE_LOST_GRACE
                ):

                    face_start_time = None
                    already_roasted = False

            cv2.imshow(
                "TRASH_TALKER",
                frame
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                print("Stopping camera...")
                break

    except KeyboardInterrupt:

        print("\nStopped by user.")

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
