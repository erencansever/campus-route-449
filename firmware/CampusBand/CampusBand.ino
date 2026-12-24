// CampusBand — ESP32 haptic wristband for Campus Route (CS 449/549, Group 28)
// Receives one-byte commands over Bluetooth LE from the web app and drives
// two vibration motors: one on the left side of the wrist, one on the right.
//   L = turn left (left motor, 2 short)    R = turn right (right motor, 1 long)
//   A = arrived (both motors, 3 short)     O = off route (left-right-left)
// Board: ESP32 DevKit (ESP32-WROOM). Arduino core: "esp32 by Espressif".

#include <BLEDevice.h>
#include <BLEServer.h>

#define SERVICE_UUID "6e400001-b5a3-f393-e0a9-e50e24dcca9e"
#define CHAR_UUID    "6e400002-b5a3-f393-e0a9-e50e24dcca9e"
const int LEFT = 25, RIGHT = 26;     // IN pins of the two motor modules

volatile char pending = 0;           // command received over BLE, executed in loop()

void buzz(int pin, int ms) { digitalWrite(pin, HIGH); delay(ms); digitalWrite(pin, LOW); }
void both(int ms) {
  digitalWrite(LEFT, HIGH); digitalWrite(RIGHT, HIGH); delay(ms);
  digitalWrite(LEFT, LOW);  digitalWrite(RIGHT, LOW);
}

class OnWrite : public BLECharacteristicCallbacks {
  void onWrite(BLECharacteristic *c) override {
    String v = c->getValue();
    if (v.length() > 0) pending = v[0];
  }
};

class OnConnect : public BLEServerCallbacks {
  void onConnect(BLEServer *s) override { Serial.println("connected"); }
  void onDisconnect(BLEServer *s) override { Serial.println("disconnected"); BLEDevice::startAdvertising(); }
};

void setup() {
  Serial.begin(115200);
  pinMode(LEFT, OUTPUT); pinMode(RIGHT, OUTPUT);
  BLEDevice::init("CampusBand");
  BLEServer *server = BLEDevice::createServer();
  server->setCallbacks(new OnConnect());
  BLEService *svc = server->createService(SERVICE_UUID);
  BLECharacteristic *ch = svc->createCharacteristic(CHAR_UUID,
      BLECharacteristic::PROPERTY_WRITE | BLECharacteristic::PROPERTY_WRITE_NR);
  ch->setCallbacks(new OnWrite());
  svc->start();
  BLEDevice::getAdvertising()->addServiceUUID(SERVICE_UUID);
  BLEDevice::startAdvertising();
  both(150);                         // short buzz = powered on and advertising
  Serial.println("CampusBand ready");
}

void loop() {
  char cmd = pending; pending = 0;
  switch (cmd) {
    case 'L': buzz(LEFT, 120); delay(100); buzz(LEFT, 120); break;
    case 'R': buzz(RIGHT, 550); break;
    case 'A': for (int i = 0; i < 3; i++) { both(120); delay(90); } break;
    case 'O': buzz(LEFT, 300); delay(100); buzz(RIGHT, 300); delay(100); buzz(LEFT, 300); break;
  }
  if (cmd) { Serial.print("cmd "); Serial.println(cmd); }
  delay(10);
}
