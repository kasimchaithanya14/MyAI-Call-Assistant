"""Phase 4 test: speak a Telugu sentence.  Run: python -m app.tts_test"""
import numpy as np
import sounddevice as sd

from app.audio_utils import wav_to_pcm
from app.brain import GREETING
from app.tts import synthesize_wav

pcm, rate = wav_to_pcm(synthesize_wav(GREETING, 22050))
sd.play(np.frombuffer(pcm, dtype=np.int16), rate)
sd.wait()
