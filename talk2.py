import os
import re
import base64
import subprocess
import random
import threading
import time

import cv2
import requests
import numpy as np
import sounddevice as sd
import soundfile as sf
import serial
from gtts import gTTS

# --- CONFIG ---
COM_PORT = "COM10"
BAUD_RATE = 9600

OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "gemma3:4b"  # Use "gemma3:12b" if your PC can handle it

CAMERA_INDEX = 0            # 0 = default webcam, 1 = external USB cam
ROAST_COOLDOWN = 12         # Seconds to wait after a roast before roasting again
DETECT_HOLD_TIME = 1.0      # Person must be in frame for 1s before roasting

EN_MODEL = os.path.join("models", "en_US-lessac-medium.onnx")
ML_MODEL = os.path.join("models", "ml_IN-arjun-medium.onnx")

IDLE_TIMEOUT = 20           # Seconds before it starts yawning
YAWN_INTERVAL = 8           # Seconds between yawns
YAWN_MAX_ANGLE = 65         # Wide yawn angle
PLAYBACK_SPEED = 1.0        # 1.0 = normal, 1.1 = slightly faster

ROAST_PROMPT = (
    "You are a savage, chaotic, rude talking dustbin in Kerala. "
    "Look closely at the person in this image—their face, expression, hair, clothes, glasses, posture, or vibe. "
    "Roast them brutally and hilariously in colloquial Malayalam based on what you actually see. "
    "Rules: Reply ONLY with 1 or 2 short, punchy sentences in Malayalam script. "
    "No English translations, no emojis, no asterisks, no politeness, no disclaimers."
)

# --- HARDWARE & STATE ---
arduino = serial.Serial(COM_PORT, BAUD_RATE, timeout=0.1)
time.sleep(2)

serial_lock = threading.Lock()
is_speaking = threading.Event()
stop_app = threading.Event()
last_activity = time.monotonic()


def set_angle(angle):
    with serial_lock:
        arduino.write(f"{angle}\n".encode())


def is_malayalam(text):
    return any("\u0D00" <= ch <= "\u0D7F" for ch in text)


def clean_text_for_tts(text):
    # Strip markdown, quotes, and extra whitespace so TTS reads cleanly
    text = re.sub(r"[*_`~#\"']", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def get_roast_from_ollama(frame):
    # Resize frame to speed up vision inference
    h, w = frame.shape[:2]
    if w > 640:
        scale = 640 / w
        frame = cv2.resize(frame, (640, int(h * scale)))

    _, buffer = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
    img_b64 = base64.b64encode(buffer).decode("utf-8")

    payload = {
        "model": OLLAMA_MODEL,
        "stream": False,
        "messages": [
            {
                "role": "user",
                "content": ROAST_PROMPT,
                "images": [img_b64]
            }
        ],
        "options": {
            "temperature": 0.9
        }
    }

    res = requests.post(OLLAMA_URL, json=payload, timeout=60)
    res.raise_for_status()
    roast = res.json()["message"]["content"]
    return clean_text_for_tts(roast)


def generate_speech(text):
    lang = "ml" if is_malayalam(text) else "en"
    audio_file = None

    # 1. Try gTTS first (Primary)
    try:
        audio_file = "speech.mp3"
        tts = gTTS(text=text, lang=lang)
        tts.save(audio_file)
    except Exception as e:
        print(f"gTTS failed ({e}). Falling back to Piper...")
        audio_file = None

    # 2. Backup: Piper (Offline)
    if audio_file is None:
        model_path = ML_MODEL if lang == "ml" else EN_MODEL
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"gTTS failed and Piper model not found at {model_path}")

        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"

        subprocess.run(
            [
                "piper",
                "--model", model_path,
                "--output_file", "speech.wav"
            ],
            input=text.encode("utf-8"),
            env=env,
            check=True,
            stderr=subprocess.PIPE
        )
        audio_file = "speech.wav"

    audio, sr = sf.read(audio_file, dtype="float32")
    if audio.ndim > 1:
        audio = audio.mean(axis=1)

    return audio, int(sr * PLAYBACK_SPEED)


def make_yawn_audio(sr=22050):
    duration = 2.6
    t = np.linspace(0, duration, int(sr * duration), endpoint=False)

    freq = np.where(
        t < 0.8,
        160 + 50 * (t / 0.8),
        210 - 90 * ((t - 0.8) / (duration - 0.8))
    )
    phase = 2 * np.pi * np.cumsum(freq) / sr

    voice = (
        0.5 * np.sin(phase)
        + 0.25 * np.sin(2 * phase)
        + 0.1 * np.sin(3 * phase)
    )
    breath = np.random.normal(0, 0.18, len(t))
    env = np.sin(np.pi * t / duration) ** 1.2
    yawn = (0.35 * voice + 0.2 * breath) * env

    return yawn.astype(np.float32), sr


def play_yawn():
    yawn_audio, sr = make_yawn_audio()
    position = 0
    finished = threading.Event()
    total_len = len(yawn_audio)

    def callback(outdata, frames, time_info, status):
        nonlocal position
        if is_speaking.is_set() or stop_app.is_set():
            finished.set()
            raise sd.CallbackStop

        end = min(position + frames, total_len)
        chunk = yawn_audio[position:end]
        outdata.fill(0)

        if len(chunk):
            outdata[:len(chunk), 0] = chunk

            progress = position / total_len
            if progress < 0.40:
                angle = int(YAWN_MAX_ANGLE * (progress / 0.40))
            elif progress < 0.65:
                angle = YAWN_MAX_ANGLE
            else:
                angle = int(YAWN_MAX_ANGLE * (1.0 - (progress - 0.65) / 0.35))

            set_angle(max(0, angle))

        position = end
        if position >= total_len:
            set_angle(0)
            finished.set()
            raise sd.CallbackStop

    try:
        with sd.OutputStream(
            samplerate=sr,
            channels=1,
            dtype="float32",
            blocksize=1024,
            callback=callback
        ):
            finished.wait()
    finally:
        if not is_speaking.is_set():
            set_angle(0)


def yawn_loop():
    while not stop_app.is_set():
        idle_time = time.monotonic() - last_activity
        if not is_speaking.is_set() and idle_time >= IDLE_TIMEOUT:
            play_yawn()
            for _ in range(YAWN_INTERVAL * 10):
                if is_speaking.is_set() or stop_app.is_set():
                    break
                time.sleep(0.1)
        else:
            time.sleep(0.2)


def play_audio(audio, sr):
    position = 0
    finished = threading.Event()
    next_change = 0
    start_time = time.monotonic()

    def callback(outdata, frames, time_info, status):
        nonlocal position, next_change

        end = min(position + frames, len(audio))
        chunk = audio[position:end]
        outdata.fill(0)

        if len(chunk):
            outdata[:len(chunk), 0] = chunk

            elapsed = time.monotonic() - start_time
            if elapsed >= next_change:
                current_angle = random.randint(0, 40)
                delay = random.uniform(0.05, 0.16)
                set_angle(current_angle)
                next_change = elapsed + delay

        position = end
        if position >= len(audio):
            set_angle(0)
            finished.set()
            raise sd.CallbackStop

    try:
        with sd.OutputStream(
            samplerate=sr,
            channels=1,
            dtype="float32",
            blocksize=512,
            callback=callback
        ):
            finished.wait()
    finally:
        set_angle(0)


def roast_worker(frame):
    global last_activity
    is_speaking.set()
    try:
        print("\nTarget locked! Generating roast via Ollama...")
        roast = get_roast_from_ollama(frame)
        print(f"Dustbin: {roast}")

        if roast:
            audio, sr = generate_speech(roast)
            print("Speaking...")
            play_audio(audio, sr)
            print("Finished.")
    except Exception as e:
        print(f"Roast error: {e}")
    finally:
        last_activity = time.monotonic()
        is_speaking.clear()


def main():
    global last_activity
    print("ROASTING DUSTBIN (VISION + OLLAMA + MALAYALAM)")
    print("Press 'q' in the camera window to quit.")

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open camera index {CAMERA_INDEX}")

    yawn_thread = threading.Thread(target=yawn_loop, daemon=True)
    yawn_thread.start()

    last_roast_end = 0
    face_first_seen = None

    try:
        while not stop_app.is_set():
            ret, frame = cap.read()
            if not ret:
                time.sleep(0.05)
                continue

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(
                gray, scaleFactor=1.2, minNeighbors=5, minSize=(80, 80)
            )

            now = time.monotonic()

            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)

            if len(faces) > 0:
                if face_first_seen is None:
                    face_first_seen = now

                held_long_enough = (now - face_first_seen) >= DETECT_HOLD_TIME
                cooldown_passed = (now - last_roast_end) >= ROAST_COOLDOWN

                if held_long_enough and cooldown_passed and not is_speaking.is_set():
                    last_roast_end = now
                    face_first_seen = None
                    # Run roast in background so the camera feed doesn't freeze
                    threading.Thread(
                        target=roast_worker,
                        args=(frame.copy(),),
                        daemon=True
                    ).start()
            else:
                face_first_seen = None

            status = "ROASTING..." if is_speaking.is_set() else "SCANNING..."
            cv2.putText(
                frame, status, (15, 35),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2
            )
            cv2.imshow("Roasting Dustbin Cam", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    except KeyboardInterrupt:
        pass

    finally:
        stop_app.set()
        cap.release()
        cv2.destroyAllWindows()
        set_angle(0)
        arduino.close()


if __name__ == "__main__":
    main()
