"""Small audio helpers (no external dependencies). PCM = 16-bit mono little-endian."""
import array
import io
import math
import sys
import wave

import numpy as np


def rms(pcm: bytes) -> float:
    n = len(pcm) // 2
    if n == 0:
        return 0.0
    samples = array.array("h")
    samples.frombytes(pcm[: n * 2])
    if sys.byteorder == "big":
        samples.byteswap()
    return math.sqrt(sum(s * s for s in samples) / n)


def normalize(pcm: bytes, target_peak: int = 20000, max_gain: float = 20.0) -> bytes:
    sample_bytes = len(pcm) // 2 * 2
    samples = array.array("h")
    samples.frombytes(pcm[:sample_bytes])
    if sys.byteorder == "big":
        samples.byteswap()
    peak = max((abs(sample) for sample in samples), default=0)
    if peak < 200:
        return pcm
    gain = min(target_peak / peak, max_gain)
    normalized = array.array(
        "h",
        (max(-32768, min(32767, int(sample * gain))) for sample in samples),
    )
    if sys.byteorder == "big":
        normalized.byteswap()
    return normalized.tobytes() + pcm[sample_bytes:]


def resample_pcm(pcm: bytes, source_rate: int, target_rate: int) -> bytes:
    """Resample mono 16-bit PCM to a new rate using linear interpolation."""
    if source_rate <= 0 or target_rate <= 0:
        raise ValueError("Sample rates must be positive")
    if len(pcm) % 2:
        raise ValueError("PCM data must contain complete 16-bit samples")
    if source_rate == target_rate or not pcm:
        return pcm

    samples = np.frombuffer(pcm, dtype=np.int16).astype(np.float64)
    output_length = round(len(samples) * target_rate / source_rate)
    positions = np.arange(output_length) * source_rate / target_rate
    resampled = np.interp(positions, np.arange(len(samples)), samples)
    return np.clip(np.rint(resampled), -32768, 32767).astype(np.int16).tobytes()


def pcm_to_wav(pcm: bytes, rate: int) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)
    return buf.getvalue()


def wav_to_pcm(wav_bytes: bytes) -> tuple[bytes, int]:
    with wave.open(io.BytesIO(wav_bytes), "rb") as w:
        return w.readframes(w.getnframes()), w.getframerate()


def duration_s(pcm: bytes, rate: int) -> float:
    return len(pcm) / 2 / rate


def chunks(data: bytes, size: int):
    for i in range(0, len(data), size):
        yield data[i : i + size]
