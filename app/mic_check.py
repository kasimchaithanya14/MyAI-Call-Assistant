"""Record 6 s from MIC_DEVICE and ask Sarvam what it heard.  python -m app.mic_check"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np, requests
from app import config
from app.audio_utils import pcm_to_wav, rms
from app.mic import record_seconds

RATE = 16000
print("Device:", config.MIC_DEVICE, "\nSpeak Telugu now for 6 seconds...")
pcm = record_seconds(6)
print("Peak level:", int(np.abs(np.frombuffer(pcm, dtype=np.int16)).max()), "| RMS:", int(rms(pcm)))
wav = pcm_to_wav(pcm, RATE)
open("test.wav", "wb").write(wav)
for lang in ["te-IN", "unknown"]:
    data = {"model": config.SARVAM_STT_MODEL, "language_code": lang}
    if config.SARVAM_STT_MODEL.startswith("saaras"):
        data["mode"] = "transcribe"
    r = requests.post("https://api.sarvam.ai/speech-to-text",
        headers={"api-subscription-key": config.SARVAM_API_KEY},
        files={"file": ("a.wav", wav, "audio/wav")}, data=data, timeout=30)
    print(f"[{lang}] status {r.status_code}: {r.text[:400]}")
