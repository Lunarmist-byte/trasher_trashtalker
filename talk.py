
import os
import io
import time
import wave
import socket
import tempfile
import threading

import numpy as np
import sounddevice as sd
import miniaudio
import requests

from gtts import gTTS
from langdetect import detect


# =========================================================
# CONFIGURATION
# =========================================================

# ESP32 SETTINGS
ESP32_IP = "192.168.13.75"
ESP32_PORT = 4210
ESP32_ADDRESS = (ESP32_IP, ESP32_PORT)

# ANDROID PHONE SERVER
# Replace this with your Windows PC's IPv4 address.
PHONE_SERVER_URL = "http://192.168.12.17:5000/push"

# AUDIO SETTINGS
SAMPLE_RATE = 24000
CHUNK_SIZE = 512

PLAYBACK_SPEED = 1.0

# SERVO SETTINGS
MIN_ANGLE = 0
MAX_ANGLE = 40

SILENCE_THRESHOLD = 0.008
MIN_ACTIVE_ANGLE = 12
SMOOTHING = 0.55

# NETWORK
PHONE_TIMEOUT = 4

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

    # Detect Malayalam Unicode characters.
    if any(
        "\u0D00" <= char <= "\u0D7F"
        for char in text
    ):
        return "ml"

    try:

        detected = detect(text)

        if detected == "ml":
            return "ml"

        return "en"

    except Exception:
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

            new_length = max(
                1,
                int(len(audio) / PLAYBACK_SPEED)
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
# CONVERT AUDIO TO WAV
# =========================================================

def audio_to_wav_bytes(audio):

    pcm = (
        np.clip(audio, -1.0, 1.0) * 32767
    ).astype(np.int16)

    buffer = io.BytesIO()

    with wave.open(buffer, "wb") as wav:

        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)

        wav.writeframes(
            pcm.tobytes()
        )

    return buffer.getvalue()


# =========================================================
# SEND AUDIO TO ANDROID PHONE
# =========================================================

def send_to_phone(audio):

    try:

        wav_data = audio_to_wav_bytes(audio)

        response = requests.post(
            PHONE_SERVER_URL,
            data=wav_data,
            headers={
                "Content-Type": "audio/wav"
            },
            timeout=PHONE_TIMEOUT
        )

        response.raise_for_status()

        print("Android phone: Audio delivered.")

    except requests.exceptions.Timeout:

        print("Android phone: Server timed out.")

    except requests.exceptions.ConnectionError:

        print("Android phone: Cannot connect to phone server.")

    except requests.exceptions.RequestException as e:

        print("Android audio transfer error:", e)

    except Exception as e:

        print("Phone audio error:", e)


def broadcast_to_phone(audio):

    # Run network transfer separately so local playback
    # and ESP32 servo movement are not delayed.
    threading.Thread(
        target=send_to_phone,
        args=(audio.copy(),),
        daemon=True
    ).start()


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

                # Play audio through PC speakers.
                stream.write(
                    chunk.reshape(-1, 1)
                )

                # Calculate volume for mouth movement.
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

        # Send the same generated voice to Android.
        broadcast_to_phone(audio)

        # Continue local PC playback and ESP32 lip sync.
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
