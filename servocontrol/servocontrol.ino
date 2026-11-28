
#include <Servo.h>

Servo mouthServo;

const int SERVO_PIN = 9;

int currentAngle = 0;
int targetAngle = 0;

unsigned long lastMove = 0;
const int MOVE_INTERVAL = 5;

void setup() {
  Serial.begin(9600);
  mouthServo.attach(SERVO_PIN);
  mouthServo.write(0);
}

void loop() {
  if (Serial.available()) {
    int angle = Serial.parseInt();

    if (angle >= 0 && angle <= 40) {
      targetAngle = angle;
    }

    while (Serial.available()) Serial.read();
  }

  if (millis() - lastMove >= MOVE_INTERVAL) {
    lastMove = millis();

    if (currentAngle < targetAngle) currentAngle++;
    else if (currentAngle > targetAngle) currentAngle--;

    mouthServo.write(currentAngle);
  }
}
