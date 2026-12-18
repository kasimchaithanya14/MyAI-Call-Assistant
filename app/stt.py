"""Phase 3: Sarvam speech-to-text (REST)."""
import requests

from app import config

URL = "https://api.sarvam.ai/speech-to-text"


def transcribe(wav_bytes: bytes, language_code: str = "te-IN") -> str:
    """Send WAV audio to Sarvam, return the transcript text ('' if nothing heard).
    Use language_code 'unknown' to let Sarvam auto-detect (Telugu/English mix)."""
    if not config.SARVAM_API_KEY:
        raise RuntimeError("SARVAM_API_KEY is missing. Add it to your .env file.")
    data = {"model": config.SARVAM_STT_MODEL, "language_code": language_code}
    if config.SARVAM_STT_MODEL.startswith("saaras"):
        data["mode"] = "transcribe"  # keep Telugu as Telugu (do not translate)
    resp = requests.post(
        URL,
        headers={"api-subscription-key": config.SARVAM_API_KEY},
        files={"file": ("audio.wav", wav_bytes, "audio/wav")},
        data=data,
        timeout=30,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"Sarvam STT error {resp.status_code}: {resp.text[:300]}")
    return (resp.json().get("transcript") or "").strip()
