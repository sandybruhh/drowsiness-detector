# Project Report
## Drowsiness / Eye Blink Detector
### BYOP — Computer Vision (Python)

---

## 1. Problem Statement

Drowsy driving is a leading cause of road accidents worldwide. According to road safety research, a significant proportion of fatal crashes involve driver fatigue, often because drowsiness impairs reaction time and judgment in ways similar to alcohol intoxication. Unlike speeding or phone use, drowsiness is an invisible condition — there are no visible signs until it is too late.

The problem I chose to solve is: **How can we detect drowsiness in real-time using a standard webcam, without any additional hardware?**

This is a genuine, observable problem. Anyone who has driven long distances, worked night shifts, or studied late knows the feeling of involuntarily closing their eyes. A low-cost, software-only solution that runs on a laptop or Raspberry Pi could make a meaningful safety difference.

---

## 2. Why This Problem Matters

- Driver fatigue contributes to an estimated 20% of road accident fatalities globally.
- Existing commercial solutions (e.g., Tesla's DMS, Volvo's Driver Alert) rely on expensive hardware or proprietary systems.
- A Python-based, open-source implementation makes this accessible to researchers, students, and developers in low-resource settings.
- The problem is directly relevant to Computer Vision — it involves face detection, landmark regression, and temporal signal analysis.

---

## 3. Approach

### 3.1 Core Algorithm — Eye Aspect Ratio (EAR)

The foundation of this project is the **Eye Aspect Ratio (EAR)** algorithm introduced by Soukupova and Cech in their 2016 paper *"Real-Time Eye Blink Detection using Facial Landmarks."*

The EAR is computed as:

```
EAR = (||p2 - p6|| + ||p3 - p5||) / (2 × ||p1 - p4||)
```

Where p1 through p6 are the six landmark points around an eye (two horizontal corners, two upper lid points, two lower lid points). When the eye is open, EAR remains approximately constant at around 0.25–0.35. When the eye closes during a blink, EAR drops sharply below 0.20.

The key insight is the difference between a **blink** (EAR drops briefly for 1–3 frames and recovers) and **drowsiness** (EAR stays low for 20+ consecutive frames).

### 3.2 Face Landmark Detection

Rather than training a custom model, I used **MediaPipe Face Mesh**, a production-grade solution from Google that detects 468 3D facial landmarks in real-time. This gave me access to precise eye landmark coordinates without requiring any training data or GPU.

The specific landmark indices used:
- **Left eye:**  `[362, 385, 387, 263, 373, 380]`
- **Right eye:** `[33, 160, 158, 133, 153, 144]`

### 3.3 System Pipeline

```
Webcam Frame
    ↓
Flip horizontally (mirror effect)
    ↓
Convert BGR → RGB
    ↓
MediaPipe Face Mesh inference
    ↓
Extract eye landmark coordinates
    ↓
Compute EAR (left + right, averaged)
    ↓
Compare EAR to threshold (0.22)
    ↓
Increment/reset consecutive frame counter
    ↓
If counter ≥ 20 frames → Alert
```

### 3.4 Software Architecture

The project is split into four modules, each with a single clear responsibility:

| Module | Responsibility |
|--------|---------------|
| `config.py` | Centralized, easily tunable constants |
| `detector.py` | EAR computation and drowsiness state machine |
| `alert.py` | Cross-platform audio alert with cooldown |
| `main.py` | Camera loop, HUD rendering, argument parsing |

This modular design means any component can be swapped independently — for example, replacing `alert.py` with an SMS gateway or CAN bus signal for an automotive integration.

---

## 4. Key Decisions

### Decision 1: MediaPipe over dlib
The original EAR paper uses dlib's 68-point face predictor. I chose MediaPipe instead because:
- MediaPipe requires no additional model file downloads (dlib requires `shape_predictor_68_face_landmarks.dat` — a 96 MB file)
- MediaPipe is faster (GPU-optimized, works at 30+ FPS on CPU)
- MediaPipe's 468 landmarks offer higher precision for eye regions

### Decision 2: Averaging both eyes
Rather than monitoring one eye, I average the EAR of both eyes. This makes the detector more robust to:
- Head tilts (one eye may be partially occluded)
- Asymmetric facial expressions
- Lighting variations across the face

### Decision 3: Configurable thresholds
All key parameters (`EAR_THRESHOLD`, `CONSEC_FRAMES`) are extracted into `config.py` rather than hardcoded. This was an important decision for usability — different users have different natural EAR values (e.g., people with naturally narrow eyes will have lower EAR even when alert).

### Decision 4: Blink vs. Drowsiness distinction
I added a `MIN_BLINK_FRAMES` parameter (default: 2 frames) to filter out noise and count only real blinks. A blink is counted when the eye closes and reopens within fewer frames than the drowsiness threshold.

---

## 5. Challenges Faced

### Challenge 1: False positives in low light
When lighting was poor, MediaPipe occasionally failed to detect the face or produced jittery landmarks, causing EAR to drop spuriously. I addressed this partially by:
- Adding a "NO FACE" status when no face is detected (suppresses alerts)
- Encouraging well-lit environments in the README

A more robust fix would be adaptive thresholding based on a rolling EAR baseline, which could be a future improvement.

### Challenge 2: Cross-platform audio
Sound alert implementation differs across Windows (`winsound`), Linux/macOS (`pygame` or terminal bell). I implemented a backend detection system in `alert.py` that gracefully falls back to a console beep if no sound library is available.

### Challenge 3: EAR variation between individuals
There is no single "universal" EAR threshold. Someone with naturally narrow eyes may have an EAR of 0.22 even when fully awake. Ideally, the system would calibrate per-user by measuring baseline EAR during the first few seconds. This was not implemented in the current version but is noted as a future improvement.

### Challenge 4: Real-time performance
Running MediaPipe + OpenCV + alert logic at 30 FPS required keeping computation lightweight. I avoided any heavy post-processing in the main loop and used a separate thread for audio playback to avoid blocking the video stream.

---

## 6. Results

The system successfully:
- Detects faces and eye landmarks in real-time at 25–30 FPS on a standard laptop
- Correctly identifies blinks and counts them
- Triggers drowsiness alerts after ~0.67 seconds of continuous eye closure (20 frames at 30 FPS)
- Displays a live HUD with EAR value, blink count, status, and FPS
- Works under normal indoor lighting conditions

---

## 7. What I Learned

**Technical skills:**
- How facial landmark detection works and how to use MediaPipe in practice
- The EAR algorithm — a beautifully simple geometric approach to blink detection
- Real-time video processing with OpenCV (frame capture, drawing, display loop)
- Modular code design — separating detection, alerting, configuration, and UI
- Cross-platform Python considerations (sound, paths)

**Conceptual understanding:**
- The difference between image-based and video-based computer vision (temporal analysis)
- How thresholds and state machines are used in real-time CV systems
- The importance of edge cases — what happens when no face is detected, or lighting is bad

**Soft skills:**
- Scoping a project to be completable and meaningful within a time constraint
- Writing documentation that is genuinely useful to someone unfamiliar with the code

---

## 8. Future Improvements

1. **Per-user EAR calibration** — measure baseline EAR for the first 5 seconds and set threshold dynamically
2. **Head pose estimation** — detect head nodding (another sign of drowsiness)
3. **PERCLOS metric** — percentage of eye closure over time (industry standard for drowsiness measurement)
4. **Mobile app** — port to Android using MediaPipe's mobile SDK
5. **Session logging** — save blink rate, alert count, and timestamps to a CSV for post-session analysis
6. **Yawn detection** — use mouth landmarks to detect yawning as an additional drowsiness signal

---

## 9. References

1. Soukupova, T., & Cech, J. (2016). *Real-Time Eye Blink Detection using Facial Landmarks.* 21st Computer Vision Winter Workshop.
2. Lugaresi, C., et al. (2019). *MediaPipe: A Framework for Perceiving and Processing Reality.* Google Research.
3. OpenCV Documentation — https://docs.opencv.org/
4. MediaPipe Face Mesh — https://google.github.io/mediapipe/solutions/face_mesh.html

---

*Submitted as part of the BYOP (Bring Your Own Project) capstone for the Computer Vision (Python) course.*
