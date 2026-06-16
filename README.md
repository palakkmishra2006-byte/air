# Studio Canvas AI 🎨✨

An interactive, full-screen digital art board powered by **OpenCV** and **MediaPipe AI Hand Tracking**. Draw in mid-air using smooth, anti-jitter stroke stabilization, customizable crayon-style textures, dynamic color switches, and advanced gesture controls.

---

## 🚀 Features

* **AI Hand Tracking:** Ditch the colored markers. Tracks bare index finger tips seamlessly using Google MediaPipe.
* **Anti-Jitter Filtering:** Uses Exponential Moving Average (EMA) mathematical smoothing to eliminate shaky hand movements for pristine lines.
* **Minimalist Professional UI:** Heads-Up Display (HUD) mimicking a clean web-application complete with rounded buttons and active selection underlines.
* **Dynamic UI Sliders:** * **Left Slider:** Adjusts brush size/thickness dynamically from fine lines to thick paint strokes.
    * **Right Slider:** Tweaks texture density grain to transition between clean ink and organic, raw wax crayon/chalk styles.
* **Prism Dynamic Mode:** Cycles through a live rainbow gradient path accompanied by twinkling glitter particles.
* **Gesture Shortcuts:** * ☝️ *One Finger Up (Index):* Paint Mode.
    * ✌️ *Two Fingers Up (Index + Middle):* Navigation / Slider Adjustment Mode.
    * ✊ *Clenched Fist:* Quick Eraser Mode (wipes out drawn paths locally).

---

## 🛠️ Installation

Ensure you have Python 3.8+ installed on your system. 

1. Clone this repository:
   ```bash
   git clone [https://github.com/yourusername/studio-canvas-ai.git](https://github.com/yourusername/studio-canvas-ai.git)
   cd studio-canvas-ai
