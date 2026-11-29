
# 🗑️ Trash_Talker

### The Dustbin That Talks Back!

What if a dustbin could react when someone throws waste improperly? What if it could actually talk back, run away, and reward people who dispose of waste correctly?

**Trash_Talker** is a smart interactive dustbin designed to make waste disposal more engaging. It reacts to user interactions by generating AI-powered trash-talk using Google's Gemini, moving away through a rover mechanism, and expressing itself through servo-controlled lid movements. Proper interaction is rewarded by automatically opening its lid.

---

## 1. Project Overview

### Problem Statement

If someone uses a dustbin improperly, the dustbin doesn't have a chance to react. Well, not anymore!

### Proposed Solution

Trash_Talker is an interactive smart dustbin that:

- **Trash Talks:** Uses Google's Gemini AI to generate humorous responses to user interactions, delivered through a smartphone web interface.
- **Runs Away:** Moves away from users who misuse it using a four-wheel rover mechanism.
- **Rewards Good Behaviour:** Automatically opens its lid using a servo motor when the user approaches appropriately.
- **Expresses Emotions:** Uses servo-controlled lid movements to imitate talking and expressions.

### Who Benefits?

The dustbin, obviously! But ultimately, the project aims to encourage responsible waste disposal through interaction, robotics and humour.

---

## 2. Technical Details

### Hardware Components

| Component | Purpose |
| --- | --- |
| Arduino | Main controller |
| MG90S Servo Motor | Dustbin lid control and expressive movements |
| Ultrasonic Sensor | Distance measurement and user detection |
| IR Sensor | Object and proximity detection |
| DC Gear Motors | Rover movement |
| Motor Driver (L298N) | Controls the DC motors |
| 4WD Rover Chassis | Provides mobility to the dustbin |
| Battery Pack | Powers the hardware system |
| Smartphone | Hosts the web interface and delivers AI-generated responses |

### Software and Technologies

- Python (if used for the backend)
- Arduino IDE
- C / C++
- HTML, CSS and JavaScript
- Google Gemini API
- Web Technologies

### Communication Protocols

- Web-based communication between the backend and smartphone interface.
- Arduino-to-backend communication through the configured connectivity mechanism.
- Gemini API integration for AI-generated responses.

---

## 3. System Architecture

The system combines robotics, sensor-based detection and artificial intelligence to control the dustbin's behaviour.

```mermaid
flowchart TD
    A["Trash_Talker Smart Dustbin"]

    A --> B["Arduino Controller"]
    A --> C["Rover Mechanism"]
    A --> D["Web Interface"]

    B --> E["Ultrasonic Sensor"]
    B --> F["IR Sensor"]
    B --> G["MG90 Servo Motor"]
    B --> H["Motor Driver (L298N)"]

    H --> I["DC Gear Motors"]
    I --> J["4WD Rover Chassis"]

    E --> K["User / Object Detection"]
    F --> K
    K --> L["Arduino Control Logic"]

    L --> M{"Behaviour Selected"}

    M -->|Good Behaviour| N["Open Dustbin Lid"]
    M -->|Improper Interaction| O["Move Away"]
    M -->|Trash Talk| P["Trigger AI Response"]

    N --> G
    O --> H

    D <--> Q["Web Backend"]
    Q <--> R["Google Gemini API"]

    R --> S["AI-Generated Trash Talk"]
    S --> D
```

---

## 4. Implementation

### How It Works

1. **Initialization:** The Arduino, sensors, servo motor and motor driver are initialized.
2. **User Detection:** The ultrasonic and IR sensors help detect nearby users and objects.
3. **Interaction Monitoring:** The system monitors user proximity and sensor readings to determine the appropriate response.
4. **AI Processing:** When a trash-talk response is triggered, the web backend communicates with Google's Gemini API to generate a contextual response.
5. **Behaviour Response:**
   - If the interaction is appropriate, the MG90 servo motor opens the dustbin lid.
   - If the dustbin is used improperly, the system triggers its trash-talk response and movement mechanism.
   - Gemini generates humorous responses that are delivered through the smartphone web interface.
6. **Expressive Movements:** The servo motor moves the lid through different positions to imitate talking and expressions.
7. **Reset:** The system returns to monitoring mode for the next interaction.

### Working Flowchart

```mermaid
flowchart TD
    A([Start]) --> B["Initialize Arduino and Sensors"]
    B --> C["Initialize Servo and Motor Driver"]
    C --> D["Monitor Surroundings"]

    D --> E{"User Detected?"}

    E -->|No| D
    E -->|Yes| F["Process Sensor Readings"]

    F --> G{"Select Behaviour"}

    G -->|Good Behaviour| H["Open Lid Using MG90 Servo"]
    H --> I["Allow Waste Disposal"]
    I --> J["Close Lid"]

    G -->|Improper Interaction| K["Trigger Trash Talk"]
    K --> L["Generate Response Using Gemini"]
    L --> M["Deliver Response Through Phone Web Interface"]
    M --> N["Move Dustbin Away"]

    J --> D
    N --> D
```

### Communication Architecture

```mermaid
flowchart LR
    A["User Interaction"] --> B["Phone Web Interface"]
    B <--> C["Web Backend"]

    C <--> D["Google Gemini API"]
    D --> E["AI-Generated Response"]
    E --> B

    F["Arduino Controller"] --> G["MG90 Servo"]
    F --> H["Motor Driver"]
    F --> I["Ultrasonic Sensor"]
    F --> J["IR Sensor"]

    H --> K["DC Gear Motors"]
    K --> L["Rover Movement"]

    G --> M["Lid Movement"]
    I --> N["Distance Detection"]
    J --> O["Proximity Detection"]

    C <--> F
```

---

## 5. Setup and Usage

### Requirements

**Hardware**

- Arduino development board
- MG90 servo motor
- Ultrasonic sensor
- IR sensor
- 4WD rover chassis
- DC gear motors
- L298N motor driver
- Connecting wires
- Breadboard / power supply
- Battery pack
- Appropriate connectivity hardware for backend communication
- Smartphone

**Software**

- Arduino IDE
- Python 3 (if required by the backend)
- Google Gemini API access
- Web browser
- Required backend and web application dependencies

### Installation

**Step 1: Clone the Repository**

```bash
git clone <repository-url>
cd Trash_Talker
```

**Step 2: Configure the Backend**

Install the required backend dependencies according to the project's configuration.

**Step 3: Configure Arduino IDE**

1. Install Arduino IDE.
2. Select the appropriate Arduino board.
3. Connect the Arduino to your computer.
4. Select the correct COM port.

**Step 4: Hardware Connections**

Connect the ultrasonic sensor, IR sensor, MG90 servo motor and motor driver to the Arduino according to the circuit diagram in the `hardware/` folder.

Connect the DC gear motors to the motor driver's output terminals and ensure the power supply is suitable for the motors and servo.

**Step 5: Configure Gemini API**

1. Obtain a Gemini API key.
2. Configure the API key securely in the backend.
3. Configure the prompts and response generation logic.
4. Verify communication with the Gemini API.

**Step 6: Upload the Code**

Upload the Arduino firmware using Arduino IDE.

**Step 7: Run the Web Application**

Start the backend and web application using the appropriate commands.

**Step 8: Test the System**

- Approach the dustbin.
- Test user and object detection.
- Check the automatic lid operation.
- Test servo-controlled talking movements.
- Test rover movement and direction control.
- Open the web interface on a smartphone.
- Test Gemini-generated trash-talk responses.
- Verify communication between the hardware and web application.

*Note: Update the installation commands, pin configurations, communication settings and filenames according to the actual source code.*

---

## 6. Demo

### Demo Video

https://drive.google.com/file/d/1TKdPi75uUsAxelIxcNUn26M3X1KO2rGg/view?usp=sharing

### Photos and Screenshots

Add project photographs, working demonstrations, rover movement videos and web interface screenshots inside the `media/` folder.

### Circuit Diagram and Block Diagram

Add circuit diagrams, Arduino connections, servo motor connections, rover chassis layout and other technical drawings inside the `hardware/` folder.

---

## 7. Challenges and Future Improvements

### Challenges Faced

- Integrating multiple sensors with the Arduino.
- Establishing reliable communication between the hardware and web application.
- Integrating Gemini API responses into the web interface.
- Coordinating the dustbin's movement and servo-controlled lid mechanisms.
- Managing power requirements for the motors and servo.
- Ensuring reliable operation during repeated user interactions.

### How We Addressed Them

[Describe the solutions and debugging approaches used by your team.]

### Future Improvements

- Improve autonomous navigation and obstacle avoidance.
- Add more expressive servo-controlled movements.
- Improve AI-generated responses using more contextual prompts.
- Enhance the smartphone web interface with additional controls.
- Introduce waste segregation capabilities.
- Add usage statistics and smart waste monitoring.

---

## 8. Credits and References

- Arduino documentation: https://docs.arduino.cc/
- Google Gemini API documentation: https://ai.google.dev/gemini-api/docs
- Python documentation: https://docs.python.org/3/
- HTML documentation: https://developer.mozilla.org/en-US/docs/Web/HTML
- JavaScript documentation: https://developer.mozilla.org/en-US/docs/Web/JavaScript

Add any additional tutorials, libraries, datasets, and open-source resources used during development.

---

## 9. Declaration

We hereby declare that **Trash_Talker** is our team's original work. All third-party libraries, tools, APIs, tutorials, and resources used in the development of this project are appropriately acknowledged and credited.

**Team Leader:** Christy Basil Anil

**Date:** 29 November 2026

---

### Let's make waste disposal less boring, one roast at a time! 🗑️
