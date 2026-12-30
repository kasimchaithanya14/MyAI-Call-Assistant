"""Phase 5: full voice agent on your laptop (mic -> Sarvam STT -> Gemini -> Sarvam TTS -> speakers).
Run:  python -m app.voice_local     (use headphones so the AI does not hear itself)
Stop: Ctrl+C
"""
import sys
sys.stdout.reconfigure(encoding="utf-8")

import json
import os
from collections import deque

import numpy as np
import sounddevice as sd

from app import config
from app.mic import MicStream
from app.audio_utils import normalize, pcm_to_wav, rms, wav_to_pcm
from app.brain import GREETING, Receptionist
from app.stt import transcribe
from app.tts import synthesize_wav

RATE = 16000
FRAME = int(RATE * 0.03)          # 30 ms frames
THRESHOLD = 300                   # run `python -m app.calibrate` and put its suggestion here
END_SILENCE_S = 1.3               # pause length that ends your turn
WAIT_FOR_SPEECH_S = 12.0          # silence detection: re-prompt after this long
PREROLL_FRAMES = 10               # keep 0.3 s before speech starts so first syllable is not cut off


def listen() -> bytes | None:
    """Record one utterance. Returns PCM, or None if the caller stayed silent."""
    pre = deque(maxlen=PREROLL_FRAMES)
    buf, started, silence, waited = bytearray(), False, 0.0, 0.0
    with MicStream() as mic:
        while True:
            pcm = mic.read()
            loud = rms(pcm) >= THRESHOLD
            if loud and not started:
                started, silence = True, 0.0
                for p in pre:
                    buf += p
                buf += pcm
            elif started:
                buf += pcm
                if loud:
                    silence = 0.0
                else:
                    silence += 0.03
                    if silence >= END_SILENCE_S:
                        return bytes(buf)
            else:
                pre.append(pcm)
                waited += 0.03
                if waited >= WAIT_FOR_SPEECH_S:
                    return None


def speak(text: str):
    pcm, rate = wav_to_pcm(synthesize_wav(text, 22050))
    sd.play(np.frombuffer(pcm, dtype=np.int16), rate)
    sd.wait()


def main():
    os.makedirs("logs", exist_ok=True)
    bot = Receptionist()
    print("AI:", GREETING)
    speak(GREETING)
    silent_turns = empty_turns = turn = 0
    while True:
        pcm = listen()
        if pcm is None:
            silent_turns += 1
            if silent_turns >= 2:
                break
            speak("హలో, మీరు లైన్‌లో ఉన్నారా?")
            continue
        silent_turns = 0
        turn += 1
        peak = int(np.abs(np.frombuffer(pcm, dtype=np.int16)).max())
        print(f"[audio] {len(pcm) / 2 / RATE:.1f}s peak={peak}")
        pcm = normalize(pcm)
        wav = pcm_to_wav(pcm, RATE)
        with open(f"logs/turn_{turn}.wav", "wb") as f:
            f.write(wav)
        try:
            text = transcribe(wav)
        except Exception as exc:
            print("STT error:", exc)
            text = ""
        print("Heard:", repr(text))
        if not text:
            empty_turns += 1
            if empty_turns >= 3:
                speak("క్షమించండి, సరిగ్గా వినపడటం లేదు. మీ వివరాలు వారికి తెలియజేస్తాను. ధన్యవాదాలు.")
                break
            speak("క్షమించండి, మళ్లీ ఒకసారి చెప్పగలరా?")
            continue
        empty_turns = 0
        reply, done = bot.reply(text)
        print("AI:", reply)
        speak(reply)
        if done:
            break
    print("\n--- Extracted enquiry ---")
    print(json.dumps(bot.extract(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
