#include <WiFi.h>
#include <WebServer.h>
#include <DNSServer.h>

const char* ssid = "ESP32_Rover";

const byte DNS_PORT = 53;
IPAddress apIP(192, 168, 4, 1);
DNSServer dnsServer;
WebServer server(80);

// Current L298N Pins
const int ENA = 32;
const int IN1 = 26;
const int IN2 = 18;
const int IN3 = 14;
const int IN4 = 19;
const int ENB = 33;

int carSpeed = 240;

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
      padding: 15px;
      touch-action: none;
      user-select: none;
      -webkit-user-select: none;
    }
    .pad {
      display: grid;
      grid-template-columns: repeat(3, 90px);
      grid-gap: 12px;
      justify-content: center;
      margin: 15px auto;
    }
    button {
      width: 90px;
      height: 85px;
      font-size: 20px;
      font-weight: bold;
      border: none;
      border-radius: 14px;
      background: #2979ff;
      color: white;
    }
    button:active { opacity: 0.7; transform: scale(0.95); }
    .stop { background: #e53935; }
    .empty { visibility: hidden; }
    .test-grid {
      display: grid;
      grid-template-columns: repeat(2, 140px);
      grid-gap: 10px;
      justify-content: center;
      margin-top: 15px;
    }
    .test-btn {
      width: 140px;
      height: 55px;
      font-size: 16px;
      background: #ff9100;
      color: #000;
    }
  </style>
</head>
<body>
  <h3>ESP32 4WD Rover</h3>
  <div id="status" style="color:#00e676;">Ready</div>

  <div class="pad">
    <button class="empty"></button>
    <button id="btnF">FWD</button>
    <button class="empty"></button>

    <button id="btnL">LEFT</button>
    <button class="stop" id="btnS">STOP</button>
    <button id="btnR">RIGHT</button>

    <button class="empty"></button>
    <button id="btnB">BACK</button>
    <button class="empty"></button>
  </div>

  <h4>Hold to Test Single Pin (Full Power)</h4>
  <div class="test-grid">
    <button class="test-btn" id="t1">Test IN1 (26)</button>
    <button class="test-btn" id="t3">Test IN3 (14)</button>
    <button class="test-btn" id="t2">Test IN2 (18)</button>
    <button class="test-btn" id="t4">Test IN4 (19)</button>
  </div>

  <script>
    function sendCmd(c) {
      document.getElementById('status').innerText = 'Cmd: ' + c;
      fetch('/cmd?c=' + c).catch(() => {});
    }
    function bindBtn(id, cmd) {
      const el = document.getElementById(id);
      el.addEventListener('touchstart', (e) => { e.preventDefault(); sendCmd(cmd); }, {passive: false});
      el.addEventListener('touchend',   (e) => { e.preventDefault(); sendCmd('S'); }, {passive: false});
      el.addEventListener('mousedown',  () => sendCmd(cmd));
      el.addEventListener('mouseup',    () => sendCmd('S'));
    }
    bindBtn('btnF', 'F');
    bindBtn('btnB', 'B');
    bindBtn('btnL', 'L');
    bindBtn('btnR', 'R');
    bindBtn('t1', '1');
    bindBtn('t2', '2');
    bindBtn('t3', '3');
    bindBtn('t4', '4');
    document.getElementById('btnS').addEventListener('click', () => sendCmd('S'));
  </script>
</body>
</html>
)rawliteral";

void stopRover() {
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, LOW);
  digitalWrite(ENA, LOW);
  digitalWrite(ENB, LOW);
}

void setMotors(int in1, int in2, int in3, int in4, int spd) {
  stopRover();
  delay(5);
  digitalWrite(IN1, in1);
  digitalWrite(IN2, in2);
  digitalWrite(IN3, in3);
  digitalWrite(IN4, in4);
  if (spd >= 250) {
    digitalWrite(ENA, HIGH);
    digitalWrite(ENB, HIGH);
  } else {
    analogWrite(ENA, spd);
    analogWrite(ENB, spd);
  }
}

void handleRoot() {
  server.send(200, "text/html", INDEX_HTML);
}

void handleCmd() {
  if (server.hasArg("c") && server.arg("c").length() > 0) {
    char cmd = server.arg("c")[0];
    switch (cmd) {
      // Main drive buttons
      case 'F': setMotors(HIGH, LOW, HIGH, LOW, carSpeed); break;
      case 'B': setMotors(LOW, HIGH, LOW, HIGH, carSpeed); break;
      case 'L': setMotors(LOW, HIGH, HIGH, LOW, carSpeed); break;
      case 'R': setMotors(HIGH, LOW, LOW, HIGH, carSpeed); break;
      case 'S': stopRover(); break;

      // Single-pin hardware diagnostics (Full 255 power)
      case '1': setMotors(HIGH, LOW, LOW, LOW, 255); break; // Only IN1
      case '2': setMotors(LOW, HIGH, LOW, LOW, 255); break; // Only IN2
      case '3': setMotors(LOW, LOW, HIGH, LOW, 255); break; // Only IN3
      case '4': setMotors(LOW, LOW, LOW, HIGH, 255); break; // Only IN4
    }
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

  WiFi.mode(WIFI_AP);
  WiFi.softAPConfig(apIP, apIP, IPAddress(255, 255, 255, 0));
  WiFi.softAP(ssid);

  dnsServer.start(DNS_PORT, "*", apIP);
  server.on("/", handleRoot);
  server.on("/cmd", handleCmd);
  server.on("/generate_204", handleRoot);
  server.on("/hotspot-detect.html", handleRoot);
  server.on("/ncsi.txt", handleRoot);
  server.onNotFound(handleRoot);
  server.begin();
}

void loop() {
  dnsServer.processNextRequest();
  server.handleClient();
}