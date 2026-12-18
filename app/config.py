import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

SARVAM_API_KEY = os.getenv("SARVAM_API_KEY", "")
SARVAM_STT_MODEL = os.getenv("SARVAM_STT_MODEL", "saaras:v3")
SARVAM_TTS_MODEL = os.getenv("SARVAM_TTS_MODEL", "bulbul:v3")
SARVAM_TTS_SPEAKER = os.getenv("SARVAM_TTS_SPEAKER", "priya")
_mic_device = os.getenv("MIC_DEVICE", "").strip()
MIC_DEVICE = int(_mic_device) if _mic_device else None

WS_TOKEN = os.getenv("WS_TOKEN", "")
SAMPLE_RATE = int(os.getenv("SAMPLE_RATE", "8000"))

MAKE_WEBHOOK_URL = os.getenv("MAKE_WEBHOOK_URL", "")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "")
