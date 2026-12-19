import math, struct
from app.audio_utils import normalize, pcm_to_wav, resample_pcm, wav_to_pcm, rms
from app.telephony import UtteranceDetector


def tone(ms, rate=8000, amp=8000):
    n = int(rate * ms / 1000)
    return b"".join(struct.pack("<h", int(amp * math.sin(i / 5))) for i in range(n))


def silence(ms, rate=8000):
    return b"\x00\x00" * int(rate * ms / 1000)


def test_wav_roundtrip():
    pcm = tone(100)
    out, rate = wav_to_pcm(pcm_to_wav(pcm, 8000))
    assert out == pcm and rate == 8000


def test_resample_pcm():
    pcm = tone(100, rate=48000)
    resampled = resample_pcm(pcm, 48000, 16000)
    assert len(resampled) == 1600 * 2
    assert rms(resampled) > 0


def test_normalize_increases_quiet_audio_without_clipping():
    pcm = tone(100, amp=1000)
    normalized = normalize(pcm)
    peak = max(abs(sample) for sample in struct.unpack(f"<{len(normalized) // 2}h", normalized))
    assert 19000 <= peak <= 20000
    assert normalize(silence(100)) == silence(100)


def test_vad_detects_utterance():
    vad = UtteranceDetector(8000)
    result = None
    for _ in range(10):
        vad.feed(tone(100))
    for _ in range(12):
        result = vad.feed(silence(100)) or result
    assert result is not None and rms(result) > 0


def test_vad_ignores_silence():
    vad = UtteranceDetector(8000)
    assert all(vad.feed(silence(100)) is None for _ in range(30))
