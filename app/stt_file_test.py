"""Transcribe a saved audio file.  python -m app.stt_file_test sample.mp3"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
import requests
from app import config

path = sys.argv[1]
mime = "audio/mpeg" if path.lower().endswith(".mp3") else "audio/wav"
data = {"model": config.SARVAM_STT_MODEL, "language_code": "te-IN"}
if config.SARVAM_STT_MODEL.startswith("saaras"):
    data["mode"] = "transcribe"
r = requests.post("https://api.sarvam.ai/speech-to-text",
    headers={"api-subscription-key": config.SARVAM_API_KEY},
    files={"file": (path, open(path, "rb"), mime)}, data=data, timeout=60)
print(r.status_code, r.text[:600])
