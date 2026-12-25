# Campus Route — CS 449/549 Group 28

Barrier-aware campus route planner with haptic turn guidance (Sabancı University, Tuzla campus).

**Live app:** https://erencansever.github.io/campus-route-449/ (Chrome on Android)

## What is in this repository
| Path | Content |
|---|---|
| `index.html` | The whole web app (HTML + CSS + JavaScript, Leaflet 1.9.4 from cdnjs) |
| `firmware/` | ESP32 wristband firmware, wiring and protocol |

## Run
- Open the live link, or serve the folder over HTTPS (GPS and Web Bluetooth need a secure context).
- ⚙ **Settings**: condition (*Baseline* / *Barrier-aware*), position source (*Simulated walk* / *Device GPS*), wristband, study mode, Demo Day feedback, map editor.

## Hardware path
User walks → phone GPS (Geolocation API) or simulated position → JavaScript snaps it to the route and checks a 15 m geofence before each turn → cue: **ESP32 wristband over Bluetooth LE** (left/right motor), plus arrow and voice. **Fallback:** if no wristband is connected, the phone's Vibration API plays the same patterns; without vibration support (iOS), audio and visual cues remain.

## Study mode
⚙ → *Start study session* → participant code (P01, P02 …). Condition order and scenario are counterbalanced by code (4 orders). After each task the app asks 4 route-understanding questions (scored automatically), confidence (1–7), usability (UMUX-LITE, 2 items) and task ease (Single Ease Question). ⚙ → *Export study data (CSV)*.

## Privacy
Position is processed only in the browser; logs store events and distances, never coordinates. Obstacle photos stay on the phone.
