# Campus Route — CS 449/549 Group 28

Barrier-aware campus route planner with haptic turn guidance (Sabancı University, Tuzla campus).

**Live app:** https://erencansever.github.io/campus-route-449/ (Chrome on Android)

## What is in this repository
| Path | Content |
|---|---|
| `index.html` | The whole web app (HTML + CSS + JavaScript, Leaflet 1.9.4 from cdnjs) |
| `firmware/` | ESP32 wristband firmware, wiring and protocol |
| `analysis/` | Study analysis script (Wilcoxon signed-rank, rank-biserial r, chart) |

## Run
- Open the live link, or serve the folder over HTTPS (GPS and Web Bluetooth need a secure context).
- ⚙ **Settings**: condition (*Baseline* / *Barrier-aware*), position source (*Simulated walk* / *Device GPS*), wristband, study mode, Demo Day feedback, map editor.

## Hardware path
In the user study the **Android phone is the hardware**: its vibration motor gives the left/right/arrive/off-route patterns, together with the arrow and voice. The ESP32 wristband is a working extension that carries the same cues to the wrist; it was demonstrated but **not used in the study sessions**.

User walks → phone GPS (Geolocation API) or simulated position → JavaScript snaps it to the route and checks a 15 m geofence before each turn → cue: the phone's Vibration API plays the pattern, plus arrow and voice; if the ESP32 wristband is connected over Bluetooth LE, the cue goes to its left or right motor instead. without vibration support (iOS), audio and visual cues remain.

## Study mode
⚙ → *Start study session* → participant code (P01, P02 …). Condition order and scenario are counterbalanced by code (4 orders). After each task the app asks 4 route-understanding questions (scored automatically), confidence (1–7), usability (UMUX-LITE, 2 items) and task ease (Single Ease Question). ⚙ → *Export study data (CSV)*.

Analyse: `pip install -r analysis/requirements.txt` then `python analysis/analyze.py campus-route-study-*.csv --out results`.

## Privacy
Position is processed only in the browser; logs store events and distances, never coordinates. Obstacle photos stay on the phone.
