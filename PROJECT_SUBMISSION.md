# 🗑️ Trash_Talker

### The Dustbin That Talks Back!

What if a dustbin could react when someone throws waste improperly? What if it could actually talk back, run away, and reward people who dispose of waste correctly?

**Trash_Talker** is a smart interactive dustbin designed to make waste disposal more engaging. It reacts to improper waste disposal by trash-talking the user and moving away, while rewarding proper waste disposal by automatically opening its lid.

---

## 1. Project Overview

### Problem Statement
If someone uses a dustbin improperly, the dustbin doesn't have a chance to react. Well, not anymore!

### Proposed Solution
Trash_Talker is an interactive smart dustbin that:
- **Trash Talks:** Reacts when someone disposes of waste improperly.
- **Runs Away:** Moves away from users who misuse it.
- **Rewards Good Behaviour:** Automatically opens its lid when waste is placed properly.

### Who Benefits?
The dustbin, obviously! But ultimately, the project aims to encourage responsible waste disposal through interaction and humour.

---

## 2. Technical Details

### Hardware Components

| Component | Purpose |
|---|---|
| ESP32 | Main controller |
| MG90 Servo Motor | Automatic dustbin lid control |
| Ultrasonic Sensor | Distance and object detection |
| IR Sensor | Object detection |
| Camera | Capturing waste disposal activity |

### Software and Technologies

- Python
- OpenCV
- Arduino IDE
- C / C++

### Communication Protocols
- UDP
- ESP-NOW

---

## 3. System Architecture

The system combines computer vision and sensor-based detection to control the dustbin's behaviour.

```mermaid
flowchart TD
    A["Trash_Talker Smart Dustbin"]

    A --> B["ESP32"]
    A --> C["Camera"]

    B --> D["Ultrasonic Sensor"]
    B --> E["IR Sensor"]
    B --> F["MG90 Servo Motor"]

    C --> G["Python + OpenCV"]
    G <-->|"UDP / ESP-NOW"| B

    D --> H["Object / User Detection"]
    E --> I["Waste Placement Detection"]
    H --> J["ESP32 Control Logic"]
    I --> J
    G --> K["Waste Classification"]
    K --> J

    J --> L{"Waste placed properly?"}

    L -->|Yes| M["Open Dustbin Lid"]
    L -->|No| N["Trash Talk"]
    N --> O["Run Away from User"]

    M --> F
    O --> B
```

---

## 4. Implementation

### How It Works

1. **Initialization:** The ESP32, camera, and sensors are initialized.
2. **User Detection:** The ultrasonic sensor and camera help detect nearby users and objects.
3. **Waste Detection:** The camera captures images, which are processed using Python and OpenCV.
4. **Decision Making:** The detection results are communicated to the ESP32.
5. **Behaviour Response:**
   - If waste is disposed of properly, the MG90 servo motor opens the dustbin lid.
   - If the dustbin is used improperly, the system triggers its trash-talk response and movement mechanism.
6. **Reset:** The system returns to monitoring mode for the next interaction.

### Working Flowchart

```mermaid
flowchart TD
    A([Start]) --> B["Initialize ESP32, Camera and Sensors"]
    B --> C["Detect User / Object"]
    C --> D{"User detected?"}

    D -->|No| C
    D -->|Yes| E["Monitor Waste Placement"]

    E --> F["Capture Image"]
    F --> G["Process Image using Python + OpenCV"]
    G --> H{"Waste placed properly?"}

    H -->|Yes| I["Open Lid using MG90 Servo"]
    I --> J["Allow Waste Disposal"]
    J --> K["Close Lid"]
    K --> C

    H -->|No| L["Trigger Trash Talk"]
    L --> M["Play / Display Trash Talk"]
    M --> N["Move Dustbin Away"]
    N --> C
```

### Communication Architecture

```mermaid
flowchart LR
    A["Camera"] --> B["Python + OpenCV"]
    B -->|"Detection Result"| C["UDP Communication"]
    C --> D["ESP32"]

    D <-->|"ESP-NOW"| E["Other ESP32 / Controller"]

    D --> F["MG90 Servo"]
    D --> G["Ultrasonic Sensor"]
    D --> H["IR Sensor"]

    F --> I["Lid Control"]
    G --> J["Distance Detection"]
    H --> K["Waste Detection"]
```

---

## 5. Setup and Usage

### Requirements

**Hardware**
- ESP32 development board
- MG90 servo motor
- Ultrasonic sensor
- IR sensor
- Camera
- Connecting wires
- Breadboard / power supply
- Additional motor driver and drive motors for the movement mechanism

**Software**
- Arduino IDE
- Python 3
- OpenCV library
- ESP32 board package for Arduino IDE

### Installation

**Step 1: Clone the Repository**

```bash
git clone <repository-url>
cd Trash_Talker
```

**Step 2: Install Python Dependencies**

```bash
pip install opencv-python numpy
```

**Step 3: Configure Arduino IDE**

1. Install the ESP32 board package.
2. Select the appropriate ESP32 board.
3. Connect the ESP32 to your computer.
4. Select the correct COM port.

**Step 4: Hardware Connections**

Connect the ultrasonic sensor, IR sensor, and MG90 servo motor to the ESP32 according to the circuit diagram in the `hardware/` folder.

**Step 5: Upload the Code**

Upload the ESP32 firmware using Arduino IDE.

**Step 6: Run the Python Program**

```bash
python main.py
```

**Step 7: Test the System**

- Approach the dustbin.
- Test waste detection.
- Check the automatic lid operation.
- Test the improper disposal response.
- Verify communication between the Python application and ESP32.

*Note: Update the installation commands, pin configurations, and filenames according to the actual source code.*

---

## 6. Demo

### Demo Video
https://drive.google.com/file/d/1TKdPi75uUsAxelIxcNUn26M3X1KO2rGg/view?usp=sharing

### Photos and Screenshots
Add project photographs, working demonstrations, and screenshots inside the `media/` folder.

### Circuit Diagram and Block Diagram
Add circuit diagrams, hardware connections, and other technical drawings inside the `hardware/` folder.

---

## 7. Challenges and Future Improvements

### Challenges Faced
- Integrating multiple sensors with the ESP32.
- Establishing reliable communication between Python and ESP32.
- Making waste detection reliable under different lighting conditions.
- Coordinating the dustbin's movement and lid mechanisms.

### How We Addressed Them
[Describe the solutions and debugging approaches used by your team.]

### Future Improvements
- Improve waste classification using more advanced computer vision.
- Add voice interaction and more humorous responses.
- Improve movement and obstacle avoidance.
- Introduce waste segregation capabilities.
- Add usage statistics and smart waste monitoring.

---

## 8. Credits and References

- Arduino documentation: https://docs.arduino.cc/
- Espressif ESP32 documentation: https://docs.espressif.com/
- OpenCV documentation: https://docs.opencv.org/
- Python documentation: https://docs.python.org/3/

Add any additional tutorials, libraries, datasets, and open-source resources used during development.

---

## 9. Declaration

We hereby declare that **Trash_Talker** is our team's original work. All third-party libraries, tools, tutorials, and resources used in the development of this project are appropriately acknowledged and credited.

**Team Leader:** Christy Basil Anil

**Date:** 29 November 2026

---

### Let's make waste disposal less boring, one roast at a time! 🗑️
