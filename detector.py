"""
detector.py
===========
Core drowsiness detection logic.

Uses MediaPipe Face Mesh to extract eye landmarks and computes
Eye Aspect Ratio (EAR) to detect blinks and prolonged eye closure.

EAR Formula (Soukupova & Cech, 2016):
    EAR = (||p2-p6|| + ||p3-p5||) / (2 * ||p1-p4||)

    Where p1..p6 are the 6 eye landmark points:
        p1 = outer corner
        p4 = inner corner
        p2, p3 = upper lid points
        p5, p6 = lower lid points
"""

import cv2
import numpy as np
import mediapipe as mp
from scipy.spatial import distance as dist
from config import Config


# MediaPipe Face Mesh eye landmark indices
# Each set of 6 points forms the EAR polygon
LEFT_EYE_IDX  = [362, 385, 387, 263, 373, 380]
RIGHT_EYE_IDX = [33,  160, 158, 133, 153, 144]


def compute_ear(landmarks, eye_indices, img_w, img_h):
    """
    Compute Eye Aspect Ratio for a given set of eye landmark indices.

    Args:
        landmarks : MediaPipe NormalizedLandmarkList
        eye_indices: list of 6 landmark indices [p1..p6]
        img_w, img_h: frame dimensions for coordinate conversion

    Returns:
        float: EAR value
    """
    pts = []
    for idx in eye_indices:
        lm = landmarks[idx]
        pts.append((int(lm.x * img_w), int(lm.y * img_h)))

    # Vertical distances (p2-p6, p3-p5)
    A = dist.euclidean(pts[1], pts[5])
    B = dist.euclidean(pts[2], pts[4])
    # Horizontal distance (p1-p4)
    C = dist.euclidean(pts[0], pts[3])

    ear = (A + B) / (2.0 * C + 1e-6)
    return ear, pts


class DrowsinessDetector:
    """
    Detects drowsiness in real-time using Eye Aspect Ratio (EAR).

    Attributes:
        ear_threshold   : EAR below this → eye is considered closed
        consec_frames   : # of consecutive frames below threshold → alert
        blink_count     : total blinks detected in session
    """

    def __init__(self, ear_threshold=Config.EAR_THRESHOLD,
                 consec_frames=Config.CONSEC_FRAMES):
        self.ear_threshold = ear_threshold
        self.consec_frames = consec_frames

        self._frame_counter = 0   # consecutive below-threshold frames
        self._eye_closed    = False
        self.blink_count    = 0
        self.alert          = False

        # MediaPipe setup
        self._mp_face_mesh = mp.solutions.face_mesh
        self._face_mesh = self._mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self._mp_draw = mp.solutions.drawing_utils
        self._mp_styles = mp.solutions.drawing_styles

    def process(self, frame):
        """
        Process a single BGR frame.

        Returns:
            dict with keys:
                face_detected (bool)
                ear           (float)
                status        (str)  : AWAKE / DROWSY / SLEEPING
                alert         (bool) : True if drowsiness alert should fire
                blink         (bool) : True if a blink was just completed
                annotated_frame (ndarray)
        """
        h, w = frame.shape[:2]
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self._face_mesh.process(rgb)

        output = {
            "face_detected": False,
            "ear": 0.0,
            "status": "NO FACE",
            "alert": False,
            "blink": False,
            "annotated_frame": frame.copy()
        }

        if not results.multi_face_landmarks:
            self._frame_counter = 0
            self.alert = False
            return output

        # Use the first detected face
        face_landmarks = results.multi_face_landmarks[0]
        lms = face_landmarks.landmark

        # Compute EAR for both eyes
        left_ear,  left_pts  = compute_ear(lms, LEFT_EYE_IDX,  w, h)
        right_ear, right_pts = compute_ear(lms, RIGHT_EYE_IDX, w, h)
        avg_ear = (left_ear + right_ear) / 2.0

        # Draw eye contours
        annotated = frame.copy()
        self._draw_eye(annotated, left_pts,  avg_ear)
        self._draw_eye(annotated, right_pts, avg_ear)

        # Blink / drowsiness logic
        blink_detected = False
        if avg_ear < self.ear_threshold:
            self._frame_counter += 1
        else:
            # Eye just reopened
            if self._frame_counter >= Config.MIN_BLINK_FRAMES:
                self.blink_count += 1
                blink_detected = True
            self._frame_counter = 0
            self.alert = False

        # Determine status
        if self._frame_counter == 0:
            status = "AWAKE"
        elif self._frame_counter < self.consec_frames // 2:
            status = "DROWSY"
        else:
            status = "SLEEPING"
            self.alert = True

        output.update({
            "face_detected": True,
            "ear": avg_ear,
            "status": status,
            "alert": self.alert,
            "blink": blink_detected,
            "annotated_frame": annotated
        })
        return output

    def _draw_eye(self, frame, pts, ear):
        """Draw eye polygon and landmark points."""
        color = (0, 255, 0) if ear > self.ear_threshold else (0, 0, 255)
        hull = cv2.convexHull(np.array(pts))
        cv2.polylines(frame, [hull], True, color, 1)
        for pt in pts:
            cv2.circle(frame, pt, 2, color, -1)

    def reset_blink_count(self):
        self.blink_count = 0
        self._frame_counter = 0
        self.alert = False
