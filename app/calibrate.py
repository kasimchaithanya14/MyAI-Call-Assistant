"""Measure room noise and your speech level, suggest THRESHOLD.  python -m app.calibrate"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
from app.audio_utils import rms
from app.mic import record_seconds

FRAME = 480  # 30 ms at 16 kHz


def levels(pcm):
    return [rms(pcm[i * FRAME * 2:(i + 1) * FRAME * 2]) for i in range(len(pcm) // (FRAME * 2))]


input("Stay SILENT for 3 seconds. Press Enter to start...")
noise = levels(record_seconds(3))
input("Now SPEAK normally (a Telugu sentence, then another) for 6 seconds. Press Enter...")
speech = levels(record_seconds(6))

noise_peak = float(np.percentile(noise, 95))
loud = [x for x in speech if x > noise_peak]
if not loud or max(speech) < 50:
    print("\nNo speech detected (levels too low). Fix the microphone first; do not use any threshold.")
    sys.exit(1)
p20 = float(np.percentile(loud, 20))
print(f"\nNoise level (95th percentile): {noise_peak:.0f}")
print(f"Quieter parts of your speech (20th percentile): {p20:.0f}")
print(f"Suggested THRESHOLD: about {max(noise_peak * 2, min(p20, noise_peak * 4)):.0f}")
