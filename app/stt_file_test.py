"""Test Sarvam speech-to-text with a local WAV or MP3 recording."""
import sys

sys.stdout.reconfigure(encoding="utf-8")

import requests

from app import config

if len(sys.argv) < 2:
    raise SystemExit("Usage: python -m app.stt_file_test <audio-file>")

path = sys.argv[1]
mime = "audio/mpeg" if path.lower().endswith(".mp3") else "audio/wav"
data = {"model": config.SARVAM_STT_MODEL, "language_code": "te-IN"}
if config.SARVAM_STT_MODEL.startswith("saaras"):
    data["mode"] = "transcribe"

with open(path, "rb") as audio_file:
    response = requests.post(
        "https://api.sarvam.ai/speech-to-text",
        headers={"api-subscription-key": config.SARVAM_API_KEY},
        files={"file": (path, audio_file, mime)},
        data=data,
        timeout=60,
    )
print(response.status_code, response.text[:600])
