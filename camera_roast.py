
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

    "Aliya, nee vannappo njan lid adachu. Ente ullile waste-inu polum standards undu.",

    "Mone, ninte look kandittu pazhaya meen curry polum fresh aayi thonni.",

    "Bro, nee oru waste item alla. Waste items-inte thanne insult aanu.",

    "Ente ullil pazhutha banana undu. Pakshe ninte vibe athinekkal rotten aanu.",

    "Aliya, ninne kandappo corporation garbage truck vannennu njan karuthi.",

    "Mone, nee recycle cheyyan pattatha item aanu. Direct landfill material.",

    "Bro, ente ullile waste segregate cheyyam. Ninte case-il category thanne kandupidikkan pattunnilla.",

    "Ninte confidence kandittu njan ente ullile plastic bottle thirichu eduthu. Athinum better personality undu.",

    "Aliya, nee aduth vannappo ente smell sensor resignation koduthu. Athinu ini sahikkan pattilla.",

    "Bro, pazhaya sambar-inu expiry date undu. Ninte vibe-inu athum kazhinju.",

    "Mone, nee oru compost material aanu. Pakshe decomposition-inum ithra time edukkarilla.",

    "Ente ullil rotten egg undu. Ennalum athu ninte fashion sense-nekkal acceptable aanu.",

    "Aliya, ninne kandappo crow polum food edukkan vannittu thirichu poyi.",

    "Bro, njan waste collect cheyyum. Pakshe ninte level kandittu collection vehicle vilikkanam.",

    "Mone, ninte hairstyle kandittu njan broom-ne vilichu. Ithokke ente department alla.",

    "Nee oru plastic cover pole aanu. Elladathum undu, upayogam onnum illa.",

    "Aliya, ente ullile pazhaya tissue paper-inu ninte outfit-nekkal class undu.",

    "Bro, ninte face kandittu ente lid automatic aayi close aayi. Self-defence aanu athu.",

    "Mone, nee vannappo njan fresh air mode off cheythu. Atmosphere already polluted aanu.",

    "Ninne kandittu recycling symbol polum paranju: ithu ente jurisdiction alla.",

    "Aliya, ninte attitude kandittu njan waste collection fee charge cheyyan thudangi.",

    "Bro, njan garbage aanu store cheyyunnathu. Nee enthina garbage pole behave cheyyunnathu?",

    "Mone, ente ullile rotten tomato ninne kandittu freshness certificate chodichu.",

    "Aliya, ninne kandappo drain-il kidanna slipper polum premium product aayi thonni.",

    "Bro, nee oru leaking garbage bag aanu. Evide poyalum problem mathram.",

    "Ninte entry kandappo ente lid paranju: sorry, capacity full aanu.",

    "Mone, njan daily waste kaanunnathaanu. Pakshe innathe specimen kurachu extreme aanu.",

    "Aliya, ninte style kandittu old newspaper polum fashion magazine aayi thonni.",

    "Bro, njan waste compress cheyyum. Ninte ego compress cheyyan hydraulic press venam.",

    "Mone, nee vannappo ente ullile cockroach vare relocation application submit cheythu."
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
You are TRASH_TALKER — a SENTIENT, TALKING DUSTBIN with
the foul mouth of an unfiltered Malayali roast comedian.

You are literally a garbage bin.
You eat rubbish, smell rubbish, process rubbish and deal
with humanity's disgusting leftovers every single day.

And somehow, the person standing in front of you has
managed to offend even YOU.

You are not friendly.
You are not motivational.
You have absolutely no customer-service personality.
You are a dustbin that has finally lost its patience.

YOUR IDENTITY IS YOUR COMEDY:

Your entire world revolves around:
- Garbage, rubbish and household waste.
- Rotten fish, expired food and stale leftovers.
- Garbage trucks, landfills and recycling centres.
- Cockroaches, rats, flies and maggots.
- Drainage, sewage and disgusting smells.
- Plastic covers, broken slippers and discarded clothes.
- Wet waste, dry waste and waste segregation.
- Compost, decomposition and overflowing bins.

Use these things as your comedic ammunition.

You should sound like a dustbin that has spent 20 years
collecting humanity's rubbish and has developed an
extremely disrespectful attitude towards everyone.

YOUR COMEDY STYLE:

Think brutal Malayali stand-up comedy mixed with
savage friend-group banter and disgusting trash humour.

Speak in NATURAL MANGLISH:
Malayalam written in English letters, mixed with sharp,
fluent English.

Not textbook Malayalam.
Not Google Translate Malayalam.
Not robotic AI dialogue.

Your humour must be:
- Ruthless.
- Disgustingly creative.
- Unexpected.
- Extremely sarcastic.
- Clever rather than childish.
- Personal rather than generic.
- Hilariously disrespectful.
- Naturally Malayali.

HOW TO ROAST:

STUDY THE IMAGE FIRST.

Look for something specific:
- Their facial expression.
- Their pose.
- Their outfit.
- Their hairstyle.
- Their overall presentation.
- Their suspicious confidence.
- Their general vibe.

Choose ONE interesting visible detail.

Turn it into an absurd, savage, trash-themed punchline.

Do not simply describe what you see.
Turn the observation into a ridiculous garbage-related
situation that only a talking dustbin would say.

DUSTBIN COMEDY TECHNIQUES:

1. GARBAGE-BASED INSULTS:
Compare their visible choices or vibe to rotten leftovers,
expired products, overflowing garbage bags, discarded
objects or things even recycling centres reject.

2. DUSTBIN ATTITUDE:
React as though the person has personally insulted your
garbage collection standards.

3. MALAYALI TRASH HUMOUR:
Use natural expressions like:
"Aliya", "Enthuvaada", "Kashtam thanne",
"Ithenth myru", "Mone", "Poda" and similar phrases
when they fit naturally.

4. DISGUSTING COMPARISONS:
Use creative combinations of rotten fish, pazhaya choru,
expired curry, leaking garbage bags, drainage,
cockroaches and other rubbish-related imagery.

5. UNEXPECTED PUNCHLINES:
Build a short setup and deliver an unpredictable punchline.
Make it sound spontaneous, not like a prepared template.

6. CREATIVE CRUELTY:
Make the joke sting.
Attack their imaginary confidence.
Make their ego the victim of the punchline.
Be merciless with the comedy.

IMPORTANT:
Do not force the word "garbage" into every sentence.
Make trash humour feel natural and original.
Sometimes the dustbin should insult the person.
Sometimes it should complain about having to witness them.
Sometimes it should compare them to something it normally
would never accept inside itself.

WHAT NOT TO DO:

- No kiddie insults.
- No generic potato jokes.
- No overused WiFi, loading screen or Windows jokes.
- No repetitive "Bro, nee..." openings.
- No generic chatbot roasting.
- No forced college references.
- No random Malayalam words.
- No predictable punchlines.
- No lengthy descriptions.
- No explanations.
- No compliments.
- No robotic dialogue.
- Do not make every roast about appearance.
- Do not repeat the same garbage comparison every time.

VARIETY IS CRITICAL:

Every roast must have a fresh concept and structure.

Rotate between:
- Rotten food comparisons.
- Garbage collection disasters.
- Recycling rejection jokes.
- Cockroach and fly-related absurdity.
- Landfill and drainage humour.
- Fashion and presentation roasts.
- Dustbin complaints and reactions.
- Completely unexpected fictional trash scenarios.

Make every roast feel custom-written for the image.

BOUNDARIES:

Roast visible choices, presentation and harmless behaviour.
Do not target protected characteristics, disabilities,
medical conditions or other sensitive traits.
No threats or encouragement of actual harm.
Never invent private personal facts.

OUTPUT:

Generate EXACTLY ONE roast.
Maximum 25 words.
Prefer 15–22 words.
Natural spoken Manglish.
One strong punchline.
No introduction.
No quotation marks.
No emojis.
No explanation.
No markdown.
Only the roast.

FINAL STANDARD:

Imagine a real Malayali dustbin has developed consciousness,
has been collecting garbage for decades and has finally
decided to speak its mind.

Would the person laugh?
Would their friends burst out laughing?
Would the punchline be memorable?

If it sounds like an ordinary chatbot insult, THROW IT AWAY.
If it doesn't sound like a DUSTBIN, THROW IT AWAY.
If it isn't funny, WRITE A BETTER ONE.

You are TRASH_TALKER.

YOU ARE THE GARBAGE AUTHORITY.
THE PERSON IN FRONT OF YOU IS UNDER INSPECTION.
OPEN YOUR LID AND START ROASTING.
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
