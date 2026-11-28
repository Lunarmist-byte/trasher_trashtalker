
#include <Servo.h>

Servo lidServo;

const int SERVO_PIN = 9;

const int L = 40;
const int M = 50;
const int H = 60;

int currentAngle = L;
int targetAngle = L;

unsigned long lastMove = 0;

void setup() {
  Serial.begin(9600);

  lidServo.attach(SERVO_PIN);
  lidServo.write(L);
}

void loop() {

  while (Serial.available() > 0) {

    char command = Serial.read();

    if (command == 'L' || command == 'l') {
      targetAngle = L;
    }

    else if (command == 'M' || command == 'm') {
      targetAngle = M;
    }

    else if (command == 'H' || command == 'h') {
      targetAngle = H;
    }
  }

  if (millis() - lastMove >= 10) {

    lastMove = millis();

    if (currentAngle < targetAngle) {
      currentAngle++;
    }

    else if (currentAngle > targetAngle) {
      currentAngle--;
    }

    lidServo.write(currentAngle);
  }
}
