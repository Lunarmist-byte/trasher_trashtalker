#include <WiFi.h>
#include <WebServer.h>
#include <DNSServer.h>

// Open Wi-Fi Access Point (no password)
const char* ssid = "ESP32_Rover";

const byte DNS_PORT = 53;
IPAddress apIP(192, 168, 4, 1);
DNSServer dnsServer;
WebServer server(80);

// L298N Motor Driver Pins
const int ENA = 32;  // Left motors speed (PWM)
const int IN1 = 26;  // Left motors direction 1
const int IN2 = 27;  // Left motors direction 2
const int IN3 = 14;  // Right motors direction 1
const int IN4 = 12;  // Right motors direction 2
const int ENB = 33;  // Right motors speed (PWM)

int carSpeed = 200;  // Default speed (0 to 255)

// Mobile-friendly D-Pad & Speed Slider Web Page
const char INDEX_HTML[] PROGMEM = R"rawliteral(
<!DOCTYPE html>
<html>
<head>
  <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no">
  <title>ESP32 Rover</title>
  <style>
    body {
      font-family: Arial, sans-serif;
      background: #121212;
      color: #ffffff;
      text-align: center;
      margin: 0;
      padding: 20px;
      user-select: none;
      -webkit-user-select: none;
    }
    h2 { margin-bottom: 10px; }
    .pad {
      display: grid;
      grid-template-columns: repeat(3, 90px);
      grid-gap: 12px;
      justify-content: center;
      margin: 25px auto;
    }
    button {
      width: 90px;
      height: 90px;
      font-size: 24px;
      font-weight: bold;
      border: none;
      border-radius: 16px;
      background: #2979ff;
      color: white;
      touch-action: manipulation;
    }
    button:active { background: #00b0ff; transform: scale(0.95); }
    .stop { background: #e53935; }
    .stop:active { background: #ff5252; }
    .empty { visibility: hidden; }
    .slider-box { margin-top: 20px; }
    input[type=range] { width: 260px; height: 30px; }
  </style>
</head>
<body>
  <h2>ESP32 4WD Rover</h2>
  <div class="pad">
    <button class="empty"></button>
    <button onpointerdown="sendCmd('F')" onpointerup="sendCmd('S')" onpointerleave="sendCmd('S')">&#9650;</button>
    <button class="empty"></button>

    <button onpointerdown="sendCmd('L')" onpointerup="sendCmd('S')" onpointerleave="sendCmd('S')">&#9664;</button>
    <button class="stop" onclick="sendCmd('S')">STOP</button>
    <button onpointerdown="sendCmd('R')" onpointerup="sendCmd('S')" onpointerleave="sendCmd('S')">&#9654;</button>

    <button class="empty"></button>
    <button onpointerdown="sendCmd('B')" onpointerup="sendCmd('S')" onpointerleave="sendCmd('S')">&#9660;</button>
    <button class="empty"></button>
  </div>

  <div class="slider-box">
    <label>Speed: <span id="spdVal">200</span></label><br>
    <input type="range" min="100" max="255" value="200" oninput="setSpeed(this.value)">
  </div>

  <script>
    function sendCmd(c) {
      fetch('/cmd?c=' + c).catch(() => {});
    }
    function setSpeed(v) {
      document.getElementById('spdVal').innerText = v;
      fetch('/speed?v=' + v).catch(() => {});
    }
  </script>
</body>
</html>
)rawliteral";

void driveMotors(int leftSpeed, int rightSpeed) {
  if (leftSpeed > 0) {
    digitalWrite(IN1, HIGH);
    digitalWrite(IN2, LOW);
  } else if (leftSpeed < 0) {
    digitalWrite(IN1, LOW);
    digitalWrite(IN2, HIGH);
  } else {
    digitalWrite(IN1, LOW);
    digitalWrite(IN2, LOW);
  }

  if (rightSpeed > 0) {
    digitalWrite(IN3, HIGH);
    digitalWrite(IN4, LOW);
  } else if (rightSpeed < 0) {
    digitalWrite(IN3, LOW);
    digitalWrite(IN4, HIGH);
  } else {
    digitalWrite(IN3, LOW);
    digitalWrite(IN4, LOW);
  }

  analogWrite(ENA, abs(leftSpeed));
  analogWrite(ENB, abs(rightSpeed));
}

void stopRover() {
  driveMotors(0, 0);
}

void handleRoot() {
  server.send(200, "text/html", INDEX_HTML);
}

void handleCmd() {
  if (server.hasArg("c")) {
    char cmd = server.arg("c")[0];
    switch (cmd) {
      case 'F': driveMotors(carSpeed, carSpeed);   break;
      case 'B': driveMotors(-carSpeed, -carSpeed); break;
      case 'L': driveMotors(-carSpeed, carSpeed);  break;
      case 'R': driveMotors(carSpeed, -carSpeed);  break;
      case 'S': stopRover();                       break;
    }
  }
  server.send(200, "text/plain", "OK");
}

void handleSpeed() {
  if (server.hasArg("v")) {
    carSpeed = constrain(server.arg("v").toInt(), 0, 255);
  }
  server.send(200, "text/plain", "OK");
}

void setup() {
  Serial.begin(115200);

  pinMode(ENA, OUTPUT);
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);
  pinMode(ENB, OUTPUT);
  stopRover();

  // Start Open Wi-Fi AP (no password parameter = open network)
  WiFi.mode(WIFI_AP);
  WiFi.softAPConfig(apIP, apIP, IPAddress(255, 255, 255, 0));
  WiFi.softAP(ssid);

  // Redirect all DNS requests to ESP32 IP to trigger Captive Portal
  dnsServer.start(DNS_PORT, "*", apIP);

  // Web routes + Captive Portal OS detection probes
  server.on("/", handleRoot);
  server.on("/cmd", handleCmd);
  server.on("/speed", handleSpeed);
  server.on("/generate_204", handleRoot);        // Android captive portal check
  server.on("/hotspot-detect.html", handleRoot); // Apple iOS captive portal check
  server.on("/ncsi.txt", handleRoot);            // Windows captive portal check
  server.onNotFound(handleRoot);                 // Catch-all redirect

  server.begin();
  Serial.println("Captive Portal Rover Ready! Connect to Wi-Fi: ESP32_Rover");
}

void loop() {
  dnsServer.processNextRequest();
  server.handleClient();
}
