"""
Drowsiness / Eye Blink Detector
================================
Real-time driver drowsiness detection using Eye Aspect Ratio (EAR)
and MediaPipe Face Mesh landmarks.

Author: BYOP Project
Subject: Computer Vision (Python)
"""

import cv2
import time
import argparse
from detector import DrowsinessDetector
from alert import AlertSystem
from config import Config


def parse_args():
    parser = argparse.ArgumentParser(description="Real-Time Drowsiness Detector")
    parser.add_argument("--camera", type=int, default=0, help="Camera index (default: 0)")
    parser.add_argument("--threshold", type=float, default=Config.EAR_THRESHOLD,
                        help=f"EAR threshold (default: {Config.EAR_THRESHOLD})")
    parser.add_argument("--frames", type=int, default=Config.CONSEC_FRAMES,
                        help=f"Consecutive frames for alert (default: {Config.CONSEC_FRAMES})")
    parser.add_argument("--no-sound", action="store_true", help="Disable sound alert")
    return parser.parse_args()


def draw_ui(frame, ear, blink_count, status, alert_active, fps):
    """Draw HUD overlay on the frame."""
    h, w = frame.shape[:2]

    # Background panel (top bar)
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, 90), (20, 20, 20), -1)
    cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

    # EAR value
    ear_color = (0, 255, 0) if ear > Config.EAR_THRESHOLD else (0, 0, 255)
    cv2.putText(frame, f"EAR: {ear:.3f}", (15, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.75, ear_color, 2)

    # Blink count
    cv2.putText(frame, f"Blinks: {blink_count}", (15, 60),
                cv2.FONT_HERSHEY_SIMPLEX, 0.65, (200, 200, 200), 2)

    # FPS
    cv2.putText(frame, f"FPS: {fps:.1f}", (w - 120, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.65, (180, 180, 180), 2)

    # Status
    status_color = (0, 255, 0) if status == "AWAKE" else (0, 165, 255) if status == "DROWSY" else (0, 0, 255)
    cv2.putText(frame, f"Status: {status}", (w // 2 - 80, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.75, status_color, 2)

    # ALERT banner
    if alert_active:
        overlay2 = frame.copy()
        cv2.rectangle(overlay2, (0, h - 80), (w, h), (0, 0, 200), -1)
        cv2.addWeighted(overlay2, 0.7, frame, 0.3, 0, frame)
        cv2.putText(frame, "⚠  DROWSINESS ALERT! WAKE UP!",
                    (w // 2 - 220, h - 25),
                    cv2.FONT_HERSHEY_DUPLEX, 0.95, (255, 255, 255), 2)

    # EAR threshold line indicator (bottom-right mini bar)
    bar_x, bar_y, bar_h = w - 30, 100, h - 200
    filled = int(bar_h * min(ear / 0.4, 1.0))
    cv2.rectangle(frame, (bar_x, bar_y), (bar_x + 20, bar_y + bar_h), (50, 50, 50), -1)
    bar_color = (0, 255, 0) if ear > Config.EAR_THRESHOLD else (0, 0, 255)
    cv2.rectangle(frame, (bar_x, bar_y + bar_h - filled),
                  (bar_x + 20, bar_y + bar_h), bar_color, -1)
    cv2.putText(frame, "EAR", (bar_x - 5, bar_y - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.4, (180, 180, 180), 1)

    return frame


def main():
    args = parse_args()

    print("\n" + "="*50)
    print("  🚗  Drowsiness / Eye Blink Detector")
    print("="*50)
    print(f"  Camera     : {args.camera}")
    print(f"  EAR Threshold : {args.threshold}")
    print(f"  Alert Frames  : {args.frames}")
    print(f"  Sound Alert   : {'OFF' if args.no_sound else 'ON'}")
    print("="*50)
    print("  Press 'q' to quit | 'r' to reset blink count")
    print("="*50 + "\n")

    # Initialize components
    detector = DrowsinessDetector(ear_threshold=args.threshold,
                                   consec_frames=args.frames)
    alert = AlertSystem(sound_enabled=not args.no_sound)

    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        print("[ERROR] Could not open camera. Check your camera index.")
        return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    prev_time = time.time()
    fps = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            print("[ERROR] Failed to read frame from camera.")
            break

        frame = cv2.flip(frame, 1)  # Mirror for natural feel

        # FPS calculation
        curr_time = time.time()
        fps = 1.0 / (curr_time - prev_time + 1e-6)
        prev_time = curr_time

        # Run detection
        result = detector.process(frame)

        if result["face_detected"]:
            frame = result["annotated_frame"]
            alert_active = result["alert"]
            status = result["status"]

            if alert_active:
                alert.trigger()
            else:
                alert.reset()
        else:
            alert.reset()
            result["ear"] = 0.0
            status = "NO FACE"
            alert_active = False
            cv2.putText(frame, "No face detected", (180, 240),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (100, 100, 255), 2)

        # Draw HUD
        frame = draw_ui(frame, result["ear"], detector.blink_count,
                        status, alert_active, fps)

        cv2.imshow("Drowsiness Detector", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('r'):
            detector.reset_blink_count()
            print("[INFO] Blink count reset.")

    # Cleanup
    cap.release()
    cv2.destroyAllWindows()
    alert.cleanup()

    print(f"\n[SESSION SUMMARY]")
    print(f"  Total Blinks Detected : {detector.blink_count}")
    print(f"  Total Alerts Fired    : {alert.alert_count}")
    print("  Session ended. Stay safe!\n")


if __name__ == "__main__":
    main()
