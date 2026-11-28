# 🗑️ PROJECT SUBMISSION — TRASH_TALKER
### *The only dustbin that judges you before accepting your garbage.*

## 1. Team Details

- **Team Name:** Trasher
- **Team Leader:** Christy Basil Anil
- **Team Members:** Vishnu Velayudhan, Amal S Kumar
- **Institutions:** St. Thomas College Rani, MGM College of Engineering and Technology, CAPE College of Engineering Alappuzha
- **Contact:** +91 7907443522 | magicianchristy@gmail.com

---

## 2. Project Overview

### Project Title
**Trash_Talker — Your Garbage Has a Better Reception Than You.**

### Problem Statement
Traditional dustbins silently collect garbage without interacting with users or encouraging proper waste disposal. Improper waste disposal remains a common problem, and conventional dustbins offer little motivation beyond their basic function.

We decided that perhaps the problem wasn't just the garbage. Maybe the garbage disposal experience itself was boring.

### Proposed Solution

Trash_Talker is an interactive smart dustbin that combines sensors, computer vision, artificial intelligence, speech synthesis, and robotics to make waste disposal more engaging.

The system detects users, captures visual input, generates personalized humorous responses using AI, and delivers them through speech accompanied by synchronized servo-driven mouth movements.

The dustbin is designed to react to users, encourage proper waste disposal, and provide an entertaining experience instead of silently accepting humanity's questionable decisions.

### Who Benefits?

People using the dustbin, institutions, public spaces, and waste-management initiatives.

And, most importantly, dustbins finally get to express themselves.

---

## 3. Technical Details

### Hardware

- ESP32 development board — The brain of the operation.
- MG90S servo motor — Responsible for the dustbin's mouth movements.
- Ultrasonic sensor — Detecting nearby objects and users.
- IR sensor — Supporting object and waste detection.
- Camera / smartphone camera — Visual input for computer vision.
- External regulated power supply — Keeping the servo from having a dramatic electrical breakdown.
- Dustbin body and mechanical assembly.

### Software

- Python — The main software controlling AI, vision, and speech.
- OpenCV — Face detection and image processing.
- Gemini API — AI-based visual analysis and roast generation.
- gTTS — Converting text into speech.
- Arduino IDE / C++ — ESP32 firmware.
- NumPy — Audio analysis.
- SoundDevice — Audio playback.
- Miniaudio — Audio decoding.
- Requests — API communication.

### Communication

- Wi-Fi
- UDP — Low-latency servo commands from the computer to the ESP32.
- ESP-NOW — Intended for additional wireless embedded communication.

---

## 4. Implementation

### How Trash_Talker Works

**1. Visual Detection**

A camera provides video input. OpenCV detects faces in the camera feed and extracts the detected face region.

Basically, the dustbin gets its eyes.

**2. AI-Based Analysis**

The captured image is sent to a vision-capable AI model. The model analyzes visible features such as hairstyle, clothing, accessories, and facial expression to generate a contextual humorous roast.

The goal is to make every interaction unique instead of playing the same recorded insult 500 times.

**3. Speech Generation**

The AI-generated response is converted into speech using Google Text-to-Speech, supporting English and Malayalam.

**4. Servo-Based Mouth Movement**

The Python program analyzes audio amplitude in real time and converts it into servo angle commands.

These commands are transmitted wirelessly through UDP to the ESP32, which controls the MG90S servo to create synchronized mouth movements.

**5. Sensor-Based Interaction**

Ultrasonic and IR sensors are integrated into the hardware design for detecting nearby users and objects and supporting the dustbin's interactive functionality.

The overall goal is to combine these inputs into a responsive waste disposal experience.

### Architecture

Camera → OpenCV Face Detection → Gemini AI → Roast Generation → gTTS → Audio Analysis → UDP → ESP32 → Servo Movement

Meanwhile, sensor inputs are handled by the embedded system to support user detection and waste interaction.

---

## 5. Setup and Usage

### Requirements

**Hardware:**
- ESP32
- MG90S servo motor
- Ultrasonic sensor
- IR sensor
- Camera / smartphone camera
- External regulated power supply
- Dustbin body
- Connecting wires

**Software:**
- Python 3
- Arduino IDE
- ESP32 board support
- OpenCV
- Gemini API key
- Required Python packages

### Installation

1. Install Arduino IDE and ESP32 board support.
2. Upload the ESP32 firmware.
3. Connect the servo and sensors according to the circuit.
4. Use an external regulated supply for the servo and connect the grounds together.
5. Connect the ESP32 and computer to the same Wi-Fi network.
6. Install Python and create a virtual environment.
7. Install dependencies:

```bash
pip install opencv-python requests gTTS miniaudio numpy sounddevice langdetect
```

8. Configure the camera URL in the Python code.
9. Configure the ESP32 IP address and UDP port.
10. Obtain a Gemini API key.
11. Start the program and test the camera, AI response, speech, and servo operation.

### Usage

- Start the camera feed.
- Run the Python application.
- Allow the camera to detect a face.
- The detected image is analyzed by the AI.
- A personalized response is generated.
- The dustbin speaks while the servo moves in synchronization.

**Current prototype focus:** AI-based visual roasting and speech-synchronized servo movement.

---

## 6. Demo

- **Demo Video:** To be added.
- **Photos / Screenshots:** Add to `media/`.
- **Circuit Diagram:** Add to `hardware/`.
- **Block Diagram:** Add to `hardware/`.
- **CAD / Mechanical Design:** Add if available.

Suggested demonstration:

1. Show the ESP32 and servo mechanism.
2. Demonstrate the camera feed and face detection.
3. Show the AI generating a personalized roast.
4. Play the speech output.
5. Demonstrate servo mouth synchronization.
6. Demonstrate individual sensor functionality, where operational.

---

## 7. Challenges and Future Improvements

### Challenges Faced

- Establishing stable wireless communication.
- Synchronizing servo movement with speech.
- Reducing AI and TTS latency.
- Integrating camera processing, AI, audio, and embedded hardware.
- Managing power requirements of the servo.
- Achieving reliable face detection under varying lighting conditions.

### How We Addressed Them

- Implemented UDP communication between Python and ESP32.
- Used audio amplitude analysis for dynamic servo movement.
- Used OpenCV for face detection and preprocessing.
- Separated the project into modular software components.
- Used external servo power and common grounding.
- Implemented movement limits to avoid excessive servo movement.

### Future Improvements

- Complete integration of ultrasonic and IR sensors with the interactive system.
- Implement a reliable automatic lid-opening mechanism.
- Develop a self-moving mechanism for the dustbin.
- Introduce waste classification using computer vision.
- Improve lip synchronization using phoneme-based analysis.
- Add offline AI processing.
- Introduce multiple personalities and interaction modes.
- Improve mechanical design, power management, and reliability.

**Our vision:** A dustbin that doesn't just collect garbage, but actively makes people reconsider their decisions.

---

## 8. Credits and References

- OpenCV: https://opencv.org/
- ESP32 Documentation: https://docs.espressif.com/
- Arduino: https://docs.arduino.cc/
- Gemini API: https://ai.google.dev/gemini-api/docs
- gTTS: https://gtts.readthedocs.io/
- NumPy: https://numpy.org/
- SoundDevice: https://python-sounddevice.readthedocs.io/
- Miniaudio: https://github.com/mackron/miniaudio
- Python: https://docs.python.org/3/

We acknowledge all third-party libraries, tools, APIs, and documentation used in developing the project.

---

## 9. Declaration

We hereby declare that Trash_Talker is a project developed by our team, combining embedded systems, computer vision, artificial intelligence, robotics, and speech synthesis.

Third-party resources, libraries, and APIs used in the project are acknowledged appropriately.

**Team Leader:** Christy Basil Anil

**Team Name:** Trasher

**Date:** 29 November 2026

*Trash_Talker — Because even a dustbin has standards.*
