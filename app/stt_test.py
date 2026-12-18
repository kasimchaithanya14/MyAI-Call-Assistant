"""Phase 3 test: record from mic for 6 seconds, print Telugu transcript.  Run: python -m app.stt_test"""
import sounddevice as sd

from app.audio_utils import pcm_to_wav
from app.stt import transcribe

RATE = 16000
print("Speak now (6 seconds)...")
audio = sd.rec(int(6 * RATE), samplerate=RATE, channels=1, dtype="int16")
sd.wait()
text = transcribe(pcm_to_wav(audio.tobytes(), RATE))
print("Heard:", text)
