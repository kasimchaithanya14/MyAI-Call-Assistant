"""Phase 4: Sarvam text-to-speech (REST)."""
import base64

import requests

from app import config
from app.audio_utils import wav_to_pcm

URL = "https://api.sarvam.ai/text-to-speech"


def synthesize_wav(text: str, sample_rate: int = 22050, language_code: str = "te-IN") -> bytes:
    if not config.SARVAM_API_KEY:
        raise RuntimeError("SARVAM_API_KEY is missing. Add it to your .env file.")
    resp = requests.post(
        URL,
        headers={
            "api-subscription-key": config.SARVAM_API_KEY,
            "Content-Type": "application/json",
        },
        json={
            "text": text,
            "target_language_code": language_code,
            "speaker": config.SARVAM_TTS_SPEAKER,
            "model": config.SARVAM_TTS_MODEL,
            "speech_sample_rate": sample_rate,
        },
        timeout=30,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"Sarvam TTS error {resp.status_code}: {resp.text[:300]}")
    return base64.b64decode(resp.json()["audios"][0])


def synthesize_pcm(text: str, sample_rate: int) -> bytes:
    """Raw 16-bit mono PCM at the requested rate (used for telephone audio)."""
    pcm, rate = wav_to_pcm(synthesize_wav(text, sample_rate))
    if rate != sample_rate:
        raise RuntimeError(f"TTS returned {rate} Hz, expected {sample_rate} Hz")
    return pcm
