import sys

sys.stdout.reconfigure(encoding="utf-8")

import numpy as np
import requests
import sounddevice as sd

from app import config
from app.audio_utils import pcm_to_wav, rms

print(sd.query_devices())
print("Default (input, output):", sd.default.device)

RATE = 16000
print("\nSpeak Telugu now for 6 seconds...")
a = sd.rec(int(6 * RATE), samplerate=RATE, channels=1, dtype="int16")
sd.wait()
pcm = a.tobytes()
print("Peak level:", int(np.abs(a).max()), "| RMS:", int(rms(pcm)))
wav = pcm_to_wav(pcm, RATE)
open("test.wav", "wb").write(wav)

for lang in ["te-IN", "unknown"]:
    data = {"model": config.SARVAM_STT_MODEL, "language_code": lang}
    if config.SARVAM_STT_MODEL.startswith("saaras"):
        data["mode"] = "transcribe"
    r = requests.post(
        "https://api.sarvam.ai/speech-to-text",
        headers={"api-subscription-key": config.SARVAM_API_KEY},
        files={"file": ("a.wav", wav, "audio/wav")},
        data=data,
        timeout=30,
    )
    print(f"\n[{lang}] status {r.status_code}: {r.text[:400]}")
