import os
import subprocess
import random
import threading
import time

import numpy as np
import sounddevice as sd
import soundfile as sf
import serial
from gtts import gTTS

COM_PORT = "COM10"
BAUD_RATE = 9600

EN_MODEL = os.path.join("models", "en_US-lessac-medium.onnx")
ML_MODEL = os.path.join("models", "ml_IN-arjun-medium.onnx")

IDLE_TIMEOUT = 20     # Seconds before it starts yawning
YAWN_INTERVAL = 8     # Seconds between yawns
YAWN_MAX_ANGLE = 65   # Wide yawn angle
PLAYBACK_SPEED = 1.0  # 1.0 = normal, 1.1 = slightly faster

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


def main():
    global last_activity
    print("TALKING DUSTBIN (CHAOTIC MODE - gTTS PRIMARY)")
    print("Enter English or Malayalam text. Type exit to stop.")

    yawn_thread = threading.Thread(target=yawn_loop, daemon=True)
    yawn_thread.start()

    try:
        while True:
            text = input("\nYou: ").strip()
            last_activity = time.monotonic()

            if text.lower() == "exit":
                break

            if not text:
                continue

            is_speaking.set()
            try:
                print("Generating speech...")
                audio, sr = generate_speech(text)

                print("Speaking...")
                play_audio(audio, sr)

                print("Finished.")
            finally:
                last_activity = time.monotonic()
                is_speaking.clear()

    except KeyboardInterrupt:
        pass

    finally:
        stop_app.set()
        set_angle(0)
        arduino.close()


if __name__ == "__main__":
    main()
