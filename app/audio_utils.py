"""Small audio helpers (no external dependencies). PCM = 16-bit mono little-endian."""
import array
import io
import math
import sys
import wave


def rms(pcm: bytes) -> float:
    n = len(pcm) // 2
    if n == 0:
        return 0.0
    samples = array.array("h")
    samples.frombytes(pcm[: n * 2])
    if sys.byteorder == "big":
        samples.byteswap()
    return math.sqrt(sum(s * s for s in samples) / n)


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


def normalize(pcm: bytes, target_peak: int = 20000, max_gain: float = 20.0) -> bytes:
    """Boost quiet audio so the speech model can hear it. Leaves near-silence untouched."""
    a = array.array("h")
    a.frombytes(pcm[: len(pcm) // 2 * 2])
    peak = max((abs(x) for x in a), default=0)
    if peak < 200:
        return pcm
    g = min(target_peak / peak, max_gain)
    return array.array("h", (max(-32768, min(32767, int(x * g))) for x in a)).tobytes()


def resample(pcm: bytes, src: int, dst: int) -> bytes:
    """Simple linear-interpolation resampler for 16-bit mono PCM."""
    if src == dst:
        return pcm
    a = array.array("h")
    a.frombytes(pcm[: len(pcm) // 2 * 2])
    n_out = int(len(a) * dst / src)
    out = array.array("h")
    for i in range(n_out):
        pos = i * src / dst
        j = int(pos)
        frac = pos - j
        nxt = a[j + 1] if j + 1 < len(a) else a[j]
        out.append(int(a[j] * (1 - frac) + nxt * frac))
    return out.tobytes()
