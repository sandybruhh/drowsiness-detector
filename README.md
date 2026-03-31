# 🚗 Drowsiness / Eye Blink Detector

A real-time driver drowsiness detection system using **Computer Vision** and **MediaPipe Face Mesh**. The system monitors a person's eyes through a webcam, computes the **Eye Aspect Ratio (EAR)**, and triggers an alert when prolonged eye closure (drowsiness) is detected.

---

## 📸 How It Works

The system uses the **Eye Aspect Ratio (EAR)** algorithm proposed by Soukupova & Cech (2016):

```
EAR = (||p2 - p6|| + ||p3 - p5||) / (2 × ||p1 - p4||)
```

Where `p1..p6` are six landmarks around each eye. When the eye is open, EAR stays above ~0.25. When closed (blink or drowsiness), it drops below ~0.20.

**Pipeline:**
```
Webcam Frame → MediaPipe Face Mesh → Eye Landmarks → EAR Calculation
     → Consecutive Frame Counter → Drowsiness Alert
```

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.8+ | Core language |
| OpenCV | Video capture & frame display |
| MediaPipe | Face mesh & landmark detection |
| SciPy | Euclidean distance for EAR |
| NumPy | Numerical operations |

---

## 📁 Project Structure

```
drowsiness-detector/
├── main.py           # Entry point — camera loop & HUD rendering
├── detector.py       # EAR logic & MediaPipe integration
├── alert.py          # Audio alert system (cross-platform)
├── config.py         # Tunable parameters
├── requirements.txt  # Python dependencies
└── README.md
```

---

## ⚙️ Setup & Installation

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/drowsiness-detector.git
cd drowsiness-detector
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

---

## ▶️ Running the Project

### Basic usage (default camera)
```bash
python main.py
```

### With options
```bash
# Use a different camera (e.g., external webcam)
python main.py --camera 1

# Adjust sensitivity (lower = more sensitive)
python main.py --threshold 0.20

# Change alert frame count (lower = faster alert)
python main.py --frames 15

# Disable sound alert
python main.py --no-sound
```

### Keyboard Controls
| Key | Action |
|-----|--------|
| `q` | Quit the application |
| `r` | Reset blink counter |

---

## 📊 HUD (Heads-Up Display)

The real-time overlay shows:
- **EAR value** — current Eye Aspect Ratio (green = open, red = closed)
- **Blink count** — total blinks since session started
- **Status** — `AWAKE` / `DROWSY` / `SLEEPING`
- **FPS** — current frames per second
- **EAR bar** — visual indicator of eye openness
- **Red alert banner** — shown when drowsiness is detected

---

## 🔧 Tuning Parameters

Edit `config.py` to adjust sensitivity:

```python
EAR_THRESHOLD  = 0.22   # Lower → less sensitive (more eye closure needed)
CONSEC_FRAMES  = 20     # Higher → more patience before alerting
MIN_BLINK_FRAMES = 2    # Minimum frames to count as a real blink
```

**General guidelines:**
- If too many false alerts: increase `EAR_THRESHOLD` or `CONSEC_FRAMES`
- If alerts are too slow: decrease `CONSEC_FRAMES`
- Adjust based on your lighting conditions

---

## 🔬 Key Concepts (CV Topics)

- **Facial Landmark Detection** — MediaPipe Face Mesh detects 468 3D landmarks
- **Eye Aspect Ratio (EAR)** — Geometric measure of eye openness
- **Temporal Analysis** — Consecutive frame counting for blink vs. drowsiness
- **Convex Hull** — Used to draw the eye contour polygon
- **Real-time Video Processing** — OpenCV capture and display loop

---

## ⚠️ Limitations

- Requires good lighting for reliable detection
- May struggle with glasses or sunglasses
- Performance depends on webcam frame rate
- Single-face detection only (designed for driver monitoring)

---

## 📦 Requirements

- Python 3.8 or higher
- Webcam (built-in or external)
- Works on Windows, macOS, and Linux

---

## 📄 License

This project was created as a BYOP (Bring Your Own Project) submission for a Computer Vision course.

---

## 🙏 References

- Soukupova & Cech (2016) — *Real-Time Eye Blink Detection using Facial Landmarks*
- [MediaPipe Face Mesh](https://google.github.io/mediapipe/solutions/face_mesh.html)
- [OpenCV Documentation](https://docs.opencv.org/)
