"""Microphone input that always delivers 16 kHz mono 16-bit PCM, whatever rate the device supports.
Tries: WASAPI auto-convert at 16 kHz -> plain 16 kHz -> the device's native rate (then resamples)."""
import sounddevice as sd

from app import config
from app.audio_utils import resample

TARGET = 16000


class MicStream:
    def __init__(self, frame_ms: int = 30):
        self.frame_ms = frame_ms
        self.device = config.MIC_DEVICE
        self.stream = None
        self.rate = TARGET

    def __enter__(self):
        if self.device is not None:
            info = sd.query_devices(self.device, "input")
        else:
            info = sd.query_devices(kind="input")
        api = sd.query_hostapis(info["hostapi"])["name"]
        attempts = []
        if "WASAPI" in api:
            attempts.append((TARGET, sd.WasapiSettings(auto_convert=True)))
        attempts.append((TARGET, None))
        attempts.append((int(info["default_samplerate"]), None))
        last = None
        for rate, extra in attempts:
            try:
                s = sd.InputStream(samplerate=rate, channels=1, dtype="int16",
                                   blocksize=int(rate * self.frame_ms / 1000),
                                   device=self.device, extra_settings=extra)
                s.start()
                self.stream, self.rate = s, rate
                print(f"[mic] device={self.device} api={api} opened at {rate} Hz"
                      + ("" if rate == TARGET else " (resampling to 16000)"))
                return self
            except Exception as exc:
                last = exc
        raise RuntimeError(f"Could not open microphone device {self.device}: {last}")

    def read(self) -> bytes:
        """One frame (~frame_ms) of 16 kHz PCM."""
        data, _ = self.stream.read(int(self.rate * self.frame_ms / 1000))
        pcm = data.tobytes()
        return pcm if self.rate == TARGET else resample(pcm, self.rate, TARGET)

    def __exit__(self, *exc):
        if self.stream:
            self.stream.stop()
            self.stream.close()


def record_seconds(seconds: float) -> bytes:
    """Record for a fixed time; returns 16 kHz PCM."""
    buf = bytearray()
    with MicStream() as mic:
        for _ in range(int(seconds * 1000 / mic.frame_ms)):
            buf += mic.read()
    return bytes(buf)
