"""
config.py
=========
Central configuration for the Drowsiness Detector.
Adjust these values to tune sensitivity.
"""


class Config:
    # ── EAR Thresholds ─────────────────────────────────────────────
    # EAR below this value is considered a "closed" eye.
    # Typical open-eye EAR: 0.25 – 0.35
    # Typical closed-eye EAR: < 0.20
    EAR_THRESHOLD = 0.22

    # Number of consecutive frames with EAR < threshold before alert fires.
    # At 30 FPS: 20 frames ≈ 0.67 seconds
    CONSEC_FRAMES = 20

    # Minimum frames for a blink to be counted (filters noise)
    MIN_BLINK_FRAMES = 2

    # ── Display ────────────────────────────────────────────────────
    WINDOW_TITLE = "Drowsiness Detector"
    FRAME_WIDTH  = 640
    FRAME_HEIGHT = 480
