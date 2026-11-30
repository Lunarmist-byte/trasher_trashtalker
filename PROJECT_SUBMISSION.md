# Project Submission

## 1. Team details

- **Team name:** Trasher
- **Team leader:** Christy Basil Anil
- **Team members:** Vishnu Velayudhan, Amal S Kumar
- **College / institution:** St Thomas College Rani, MGM College of Engineering and Technology, CAPE College of Engineering Alappuzha
- **Contact email or phone (team leader):** +91 7907443522 / magicianchristy@gmail.com

## 2. Project overview

- **Project title:** Trash_Talker
- **Problem statement:** If someone uses a dustbin improperly, the dustbin doesn't have a chance to react. Well, not anymore! Traditional dustbins simply sit there and collect waste, with no way to respond when someone misuses them or throws garbage carelessly. We wanted to change that by giving a dustbin the ability to sense, react, and—quite literally—talk back.
- **Proposed solution:** Trash_Talker is an interactive smart dustbin that combines sensors, robotics, a smartphone web interface, and AI-powered humour. It uses Google's Gemini API to generate funny trash-talk responses to user interactions, moves away from users through a four-wheel rover mechanism when triggered, and uses servo-controlled lid movements to express itself. When someone approaches and interacts appropriately, it can reward them by automatically opening its lid. The project transforms an ordinary waste-disposal action into an entertaining interaction with a dustbin that has a personality of its own.
- **Who benefits from this project?** The dustbin, obviously! But more importantly, Trash_Talker aims to make waste disposal more engaging for students and everyday users, encouraging responsible disposal through humour, interaction, and robotics. It also demonstrates how embedded systems, AI, sensors, and web technologies can be combined to create a playful real-world prototype.

## 3. Technical details

- **Hardware / components used:** Arduino development board, MG90S servo motor, ultrasonic sensor, IR sensor, DC gear motors, L298N motor driver, four-wheel-drive rover chassis, battery pack, smartphone, connecting wires, and supporting electronic components.
- **Software / programming languages / frameworks used:** Arduino IDE, C/C++, HTML, CSS, JavaScript, Google Gemini API, web technologies, and Python (where used for backend or supporting functionality).
- **Sensors, boards, or modules used:** Arduino controller, ultrasonic sensor for distance measurement and user detection, IR sensor for object/proximity detection, MG90S servo motor for lid and expressive movements, L298N motor driver, DC gear motors, and 4WD rover chassis.
- **Communication protocols / connectivity (if any):** Web-based communication between the smartphone interface and backend, Gemini API connectivity for AI-generated responses, and the configured communication mechanism between the Arduino controller and the software/backend.

## 4. Implementation

Trash_Talker is built around the idea of turning an ordinary dustbin into an interactive character. The physical structure houses the Arduino, sensors, servo mechanism, motor driver, and four-wheel rover chassis. The ultrasonic and IR sensors help detect nearby users and objects, and the Arduino processes these sensor inputs using the programmed control logic to determine when an interaction has taken place and which response should be triggered.

When the system detects an interaction, it can select between different behaviours. For appropriate disposal, the MG90S servo operates the lid, opening it to allow waste to be deposited. For an improper interaction, the programmed response can trigger the rover mechanism to move away while the dustbin delivers its trash-talk. The DC gear motors are controlled through the L298N motor driver, allowing the four-wheel chassis to provide movement.

The AI interaction is handled through the smartphone web interface and backend. When a trash-talk response is requested, the backend communicates with Google's Gemini API, which generates a humorous response based on the configured prompt. The response is then delivered through the smartphone interface, making the dustbin's roasts AI-generated rather than limited to a fixed set of lines. The prompt can be designed to give Trash_Talker its own sarcastic personality and style.

The servo also provides expressive movement, allowing the lid to imitate talking or react while the dustbin is responding. The overall system brings together sensor detection, embedded control, rover movement, servo actuation, web-based interaction, and AI response generation to make the dustbin react in a more entertaining and memorable way.

## 5. Setup and usage

The hardware requirements include an Arduino development board, MG90S servo motor, ultrasonic sensor, IR sensor, four-wheel rover chassis, DC gear motors, L298N motor driver, battery pack, connecting wires, smartphone, and materials for constructing the dustbin body. The software requirements include Arduino IDE, the appropriate board support package, a web browser, the project's web application and backend dependencies, and Google Gemini API access. Python 3 is required if it is used by the backend or supporting scripts.

First, assemble the dustbin body and mount the rover chassis, motors, servo, and sensors securely. Connect the ultrasonic sensor, IR sensor, servo motor, and motor driver to the Arduino according to the circuit diagram. Ensure that the motors and servo receive an appropriate power supply and that a common ground is established where required. Next, open the Arduino firmware in Arduino IDE, select the correct board and COM port, configure the pin assignments and connectivity settings, and upload the code.

Set up the web application and backend by installing the required dependencies and configuring the necessary connectivity settings. Obtain a Google Gemini API key and configure it securely on the backend. Do not expose the API key in public frontend code or commit it to the repository. Start the backend and web interface using the project's configured commands, then open the interface on a smartphone.

Before testing the complete system, verify the individual components. Check that the sensors detect objects, the servo moves to the expected positions, the motor driver controls the rover motors, and the web interface can communicate with the backend and receive Gemini-generated responses. Once these components are functioning, run the complete system and test the different interactions: approach the bin, check detection, test lid operation, trigger trash-talk, and verify the rover movement. The exact installation commands, pin configurations, and communication settings should follow the final project source code and wiring.

## 6. Demo

- **Demo video link:** https://drive.google.com/file/d/1TKdPi75uUsAxelIxcNUn26M3X1KO2rGg/view?usp=sharing
- https://youtube.com/shorts/nsUvOfKuquQ?si=YbZlrEUOy7YBmtZ4
- https://www.instagram.com/reel/DgTrCu_yDXw/?cnvx=MW9lYjM5enRyOGY2MQ==
- **Photos / screenshots:** <img width="1080" height="1440" alt="WhatsApp Image 2026-11-29 at 9 11 12 AM" src="https://github.com/user-attachments/assets/0ded757a-328a-42fd-9b15-8e38435fa6d3" />
<img width="900" height="1600" alt="WhatsApp Image 2026-11-29 at 9 11 11 AM(1)" src="https://github.com/user-attachments/assets/4d3e4109-e5b9-427a-a208-0600d20bf7c1" />
<img width="900" height="1600" alt="WhatsApp Image 2026-11-29 at 9 11 11 AM" src="https://github.com/user-attachments/assets/30d9cf79-92e9-4da9-9d5a-18f22c4e05c8" />
<img width="900" height="1600" alt="WhatsApp Image 2026-11-29 at 9 11 10 AM(1)" src="https://github.com/user-attachments/assets/f181e2bb-1d7e-44ff-a0d0-2e467baee1cb" />
<img width="960" height="1280" alt="WhatsApp Image 2026-11-29 at 9 11 10 AM" src="https://github.com/user-attachments/assets/efbde55c-3d40-4f0f-8782-16ad0c7b10ed" />
<img width="720" height="1280" alt="WhatsApp Image 2026-11-29 at 9 11 09 AM" src="https://github.com/user-attachments/assets/3c97dd23-afff-410e-a8d0-0cda1fac07ca" />

- **Circuit diagram / CAD / block diagram:<img width="1536" height="1024" alt="WhatsApp Image 2026-11-29 at 9 11 10 AM" src="https://github.com/user-attachments/assets/417e8dad-3579-457e-8bf1-3eb1db8ec474" />

## 7. Challenges and future improvements

- **Challenges faced:** Integrating sensor detection, servo control, rover movement, the web interface, and AI response generation into one working prototype; coordinating hardware responses with user interactions; ensuring reliable sensor readings; managing power requirements for the motors and servo; and establishing communication between the hardware, backend, smartphone interface, and Gemini API.
- **How you addressed them:** The system was divided into separate components so that sensor detection, motor control, servo operation, web communication, and AI response generation could be developed and tested individually. Hardware components were tested before integration, and the control logic was structured to select behaviours based on sensor inputs. The backend handles AI-related requests separately from the Arduino's hardware-control tasks, making the system easier to debug and modify.
- **What would you improve next?** Future improvements could include better autonomous navigation and obstacle avoidance, more accurate sensor detection, improved waste recognition and segregation, more expressive servo movements, context-aware AI roasts, multilingual responses, an enhanced smartphone interface, system monitoring, interaction statistics, and a more durable mechanical structure suitable for repeated real-world use.

## 8. Credits and references

The project uses Arduino documentation, Google Gemini API documentation, and relevant documentation and resources for web development, embedded programming, sensors, servo motors, motor drivers, and robotics. Libraries, tutorials, datasets, code examples, and open-source projects used during development should be listed and credited here.

- Arduino documentation: https://docs.arduino.cc/
- Google Gemini API documentation: https://ai.google.dev/gemini-api/docs
- Python documentation: https://docs.python.org/3/
- HTML: https://developer.mozilla.org/en-US/docs/Web/HTML
- JavaScript: https://developer.mozilla.org/en-US/docs/Web/JavaScript

## 9. Declaration

We confirm that Trash_Talker is our team's project work and that any third-party libraries, tools, APIs, tutorials, code examples, and other resources used in its development have been appropriately acknowledged and credited.

- **Team leader name:** Christy Basil Anil
- **Date:** 29 November 2026
