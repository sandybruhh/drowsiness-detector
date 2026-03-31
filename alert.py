"""
alert.py
========
Alert system for drowsiness detection.

Plays a beep sound when drowsiness is detected.
Supports Windows (winsound), Linux/macOS (os beep or pygame),
and falls back to a console warning gracefully.
"""

import sys
import time
import threading


class AlertSystem:
    """
    Manages audio and visual alert triggers.

    Attributes:
        sound_enabled (bool): Whether to play sound
        alert_count   (int) : Total alerts fired in session
    """

    def __init__(self, sound_enabled=True):
        self.sound_enabled = sound_enabled
        self.alert_count = 0
        self._alert_active = False
        self._last_alert_time = 0
        self._alert_cooldown = 2.0   # seconds between repeated alerts
        self._sound_thread = None

        # Detect available sound backend
        self._backend = self._detect_backend()
        if self.sound_enabled:
            print(f"[ALERT] Sound backend: {self._backend}")

    def _detect_backend(self):
        if sys.platform == "win32":
            try:
                import winsound
                return "winsound"
            except ImportError:
                pass
        try:
            import pygame
            pygame.mixer.init()
            return "pygame"
        except ImportError:
            pass
        return "console"

    def trigger(self):
        """Trigger a drowsiness alert (respects cooldown)."""
        now = time.time()
        if now - self._last_alert_time < self._alert_cooldown:
            return

        self._last_alert_time = now
        self.alert_count += 1
        self._alert_active = True

        if self.sound_enabled:
            # Run sound in background thread to avoid blocking video
            self._sound_thread = threading.Thread(target=self._play_sound, daemon=True)
            self._sound_thread.start()

    def _play_sound(self):
        try:
            if self._backend == "winsound":
                import winsound
                for _ in range(3):
                    winsound.Beep(1000, 300)
                    time.sleep(0.1)

            elif self._backend == "pygame":
                import pygame
                import numpy as np
                sample_rate = 44100
                duration    = 0.3
                freq        = 1000
                t = np.linspace(0, duration, int(sample_rate * duration), False)
                wave = (np.sin(2 * np.pi * freq * t) * 32767).astype(np.int16)
                stereo = np.column_stack([wave, wave])
                sound = pygame.sndarray.make_sound(stereo)
                for _ in range(3):
                    sound.play()
                    time.sleep(0.4)

            else:
                # Fallback: terminal bell
                print("\a⚠️  DROWSINESS ALERT! WAKE UP! \a")

        except Exception as e:
            print(f"[ALERT] Sound error: {e}")

    def reset(self):
        self._alert_active = False

    def cleanup(self):
        if self._backend == "pygame":
            try:
                import pygame
                pygame.mixer.quit()
            except Exception:
                pass
