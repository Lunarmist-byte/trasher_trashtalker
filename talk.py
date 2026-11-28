
import os
import time
import socket
import tempfile

import numpy as np
import sounddevice as sd
import miniaudio

from gtts import gTTS
from langdetect import detect, LangDetectException


# =========================================================
# CONFIGURATION
# =========================================================

ESP32_IP = "192.168.13.75"
ESP32_PORT = 4210
ESP32_ADDRESS = (ESP32_IP, ESP32_PORT)

SAMPLE_RATE = 24000
CHUNK_SIZE = 512

PLAYBACK_SPEED = 0.90

MIN_ANGLE = 0
MAX_ANGLE = 40

SILENCE_THRESHOLD = 0.008
MIN_ACTIVE_ANGLE = 12
SMOOTHING = 0.55

udp_socket = socket.socket(
    socket.AF_INET,
    socket.SOCK_DGRAM
)


# =========================================================
# SERVO COMMUNICATION
# =========================================================

def send_servo_angle(angle):

    angle = int(
        max(MIN_ANGLE, min(MAX_ANGLE, angle))
    )

    try:
        udp_socket.sendto(
            str(angle).encode("utf-8"),
            ESP32_ADDRESS
        )
    except OSError as e:
        print("Servo communication error:", e)


def finish_speech():

    try:
        udp_socket.sendto(
            b"END",
            ESP32_ADDRESS
        )
    except OSError:
        pass


# =========================================================
# LANGUAGE DETECTION
# =========================================================

def detect_language(text):

    if any(
        "\u0D00" <= char <= "\u0D7F"
        for char in text
    ):
        return "ml"

    try:
        return "ml" if detect(text) == "ml" else "en"

    except (LangDetectException, Exception):
        return "en"


# =========================================================
# TEXT TO SPEECH
# =========================================================

def generate_speech(text, language):

    temp_file = None

    try:

        with tempfile.NamedTemporaryFile(
            suffix=".mp3",
            delete=False
        ) as temp:
            temp_file = temp.name

        gTTS(
            text=text,
            lang=language,
            slow=False
        ).save(temp_file)

        decoded = miniaudio.decode_file(
            temp_file,
            output_format=miniaudio.SampleFormat.FLOAT32,
            nchannels=1,
            sample_rate=SAMPLE_RATE
        )

        audio = np.asarray(
            decoded.samples,
            dtype=np.float32
        )

        if audio.size == 0:
            raise ValueError("Empty audio generated.")

        if PLAYBACK_SPEED != 1.0:

            new_length = int(
                len(audio) / PLAYBACK_SPEED
            )

            audio = np.interp(
                np.linspace(
                    0,
                    len(audio) - 1,
                    new_length
                ),
                np.arange(len(audio)),
                audio
            ).astype(np.float32)

        return audio

    finally:

        if temp_file and os.path.exists(temp_file):

            try:
                os.remove(temp_file)
            except OSError:
                pass


# =========================================================
# AUDIO TO SERVO ANGLE
# =========================================================

def audio_to_angle(rms):

    if rms < SILENCE_THRESHOLD:
        return MIN_ANGLE

    intensity = min(
        rms / 0.12,
        1.0
    )

    angle = MIN_ACTIVE_ANGLE + (
        intensity * (MAX_ANGLE - MIN_ACTIVE_ANGLE)
    )

    return int(angle)


# =========================================================
# AUDIO PLAYBACK + SERVO SYNC
# =========================================================

def play_audio(audio):

    current_angle = MIN_ANGLE

    print("Speech started...")

    send_servo_angle(MIN_ANGLE)

    try:

        with sd.OutputStream(
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="float32",
            blocksize=CHUNK_SIZE
        ) as stream:

            for start in range(
                0,
                len(audio),
                CHUNK_SIZE
            ):

                chunk = audio[
                    start:start + CHUNK_SIZE
                ]

                if len(chunk) == 0:
                    break

                stream.write(
                    chunk.reshape(-1, 1)
                )

                rms = float(
                    np.sqrt(
                        np.mean(chunk ** 2)
                    )
                )

                target_angle = audio_to_angle(rms)

                current_angle = (
                    SMOOTHING * current_angle
                    + (1.0 - SMOOTHING) * target_angle
                )

                send_servo_angle(current_angle)

    except Exception as e:

        print("Audio playback error:", e)

    finally:

        send_servo_angle(MIN_ANGLE)
        finish_speech()

        print("Speech completed.")


# =========================================================
# SPEAK
# =========================================================

def speak(text):

    if not text or not text.strip():
        return

    print("\nGenerating speech...")

    language = detect_language(text)

    print("Detected language:", language)

    try:

        audio = generate_speech(
            text,
            language
        )

        play_audio(audio)

    except Exception as e:

        print("Speech generation error:", e)

        send_servo_angle(MIN_ANGLE)
        finish_speech()


# =========================================================
# MANUAL TEST
# =========================================================

def main():

    print("TRASH_TALKER SPEECH TEST")
    print("Type exit to stop.")

    try:

        while True:

            text = input("\nEnter text: ").strip()

            if text.lower() == "exit":
                break

            if text:
                speak(text)

    except KeyboardInterrupt:
        print("\nStopping...")

    finally:

        send_servo_angle(MIN_ANGLE)
        finish_speech()
        udp_socket.close()


if __name__ == "__main__":
    main()
