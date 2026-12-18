"""Phase 6: per-call logic for the Exotel Voicebot (WebSocket) stream:
   energy-based voice-activity detection that turns a stream of audio chunks into utterances."""
from app.audio_utils import duration_s, rms


class UtteranceDetector:
    def __init__(self, rate: int, threshold: float = 500.0,
                 end_silence_s: float = 0.9, min_speech_s: float = 0.3, max_s: float = 15.0):
        self.rate = rate
        self.threshold = threshold
        self.end_silence_s = end_silence_s
        self.min_speech_s = min_speech_s
        self.max_s = max_s
        self.reset()

    def reset(self):
        self.buf = bytearray()
        self.speech_s = 0.0
        self.silence_s = 0.0
        self.active = False

    def feed(self, pcm: bytes) -> bytes | None:
        """Feed one audio chunk. Returns a complete utterance (PCM) when the caller stops talking."""
        d = duration_s(pcm, self.rate)
        if rms(pcm) >= self.threshold:
            self.active = True
            self.silence_s = 0.0
            self.speech_s += d
            self.buf += pcm
        elif self.active:
            self.silence_s += d
            self.buf += pcm
        else:
            return None
        total = duration_s(bytes(self.buf), self.rate)
        if self.silence_s >= self.end_silence_s or total >= self.max_s:
            out = bytes(self.buf) if self.speech_s >= self.min_speech_s else None
            self.reset()
            return out
        return None
