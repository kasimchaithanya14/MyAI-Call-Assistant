import math, struct
from app.audio_utils import pcm_to_wav, wav_to_pcm, rms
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


def test_normalize_boosts_quiet_audio():
    from app.audio_utils import normalize
    quiet = tone(100, amp=500)
    assert rms(normalize(quiet)) > rms(quiet) * 5
    assert normalize(silence(100)) == silence(100)


def test_resample_length():
    from app.audio_utils import resample
    out = resample(tone(100, rate=8000), 8000, 16000)
    assert abs(len(out) - 2 * len(tone(100, rate=8000))) <= 4
