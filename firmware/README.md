# CampusBand wristband (ESP32)

## Parts
| Part | Qty |
|---|---|
| ESP32 DevKit (ESP32-WROOM-32; NodeMCU-32S / ESP32-S works unchanged) | 1 |
| Vibration motor module with on-board driver (VCC / GND / IN) | 2 |
| Female–female jumper wires | ~6 |
| USB power bank + cable | 1 |
| Elastic or hook-and-loop wristband | 1 |

Bare coin motors also work: per motor use an NPN transistor (2N2222), a 1 kΩ base resistor and a 1N4148 flyback diode across the motor.

## Wiring
```
Left motor module:   VCC → 3V3 (or 5V/VIN if too weak)   GND → GND   IN → GPIO 25
Right motor module:  VCC → 3V3 (or 5V/VIN if too weak)   GND → GND   IN → GPIO 26
ESP32                USB → power bank
```
Place the left motor on the left (inner) side of the wrist and the right motor on the right (outer) side, at least 4–5 cm apart.

## Flash
1. Arduino IDE → Boards Manager → install **esp32 by Espressif**.
2. Select *ESP32 Dev Module*, open `CampusBand/CampusBand.ino`, upload.
3. The band buzzes once when it is ready and advertising as **CampusBand**.

## Test without the app
Phone app **nRF Connect** → connect to *CampusBand* → write the text `L`, `R`, `A` or `O` to characteristic `6e400002-…`.

## Use with the web app
Open the app in **Chrome on Android** (HTTPS) → ⚙ → **Connect wristband** → choose *CampusBand*. Turn cues are then sent to the band. If the band disconnects, the phone's own vibration takes over automatically (fallback mode).

## Protocol
| Byte | Event | Motors |
|---|---|---|
| `L` | turn left | left, 2 × 120 ms |
| `R` | turn right | right, 1 × 550 ms |
| `A` | arrived | both, 3 × 120 ms |
| `O` | off route | left–right–left, 300 ms each |
