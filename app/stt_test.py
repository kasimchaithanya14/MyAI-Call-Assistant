"""Phase 3 test: record from mic for 6 seconds, print Telugu transcript.  Run: python -m app.stt_test"""
import sounddevice as sd

from app import config
from app.audio_utils import pcm_to_wav, resample_pcm
from app.stt import transcribe

RATE = 16000
device = sd.query_devices(config.MIC_DEVICE, "input")
source_rate = int(device["default_samplerate"])
print("Speak now (6 seconds)...")
audio = sd.rec(
    int(6 * source_rate),
    samplerate=source_rate,
    channels=1,
    dtype="int16",
    device=config.MIC_DEVICE,
)
sd.wait()
pcm = resample_pcm(audio.tobytes(), source_rate, RATE)
text = transcribe(pcm_to_wav(pcm, RATE))
print("Heard:", text)
