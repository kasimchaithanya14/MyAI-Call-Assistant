"""Phase 5: full voice agent on your laptop (mic -> Sarvam STT -> Gemini -> Sarvam TTS -> speakers).
Run:  python -m app.voice_local     (use headphones to avoid the AI hearing itself)
Stop: Ctrl+C
"""
from collections import deque
import json
import os
import sys

import numpy as np
import sounddevice as sd

from app import config
from app.audio_utils import normalize, pcm_to_wav, resample_pcm, rms, wav_to_pcm
from app.brain import GREETING, Receptionist
from app.stt import transcribe
from app.tts import synthesize_wav

RATE = 16000
FRAME_DURATION_S = 0.03
PREROLL_FRAMES = 10
THRESHOLD = 500                   # raise if background noise triggers; lower if it can't hear you
END_SILENCE_S = 1.0
WAIT_FOR_SPEECH_S = 12.0          # silence detection: re-prompt after this long


def listen() -> bytes | None:
    """Record one utterance. Returns PCM, or None if the caller stayed silent."""
    pre = deque(maxlen=PREROLL_FRAMES)
    buf, started, silence, waited = bytearray(), False, 0.0, 0.0
    device = sd.query_devices(config.MIC_DEVICE, "input")
    source_rate = int(device["default_samplerate"])
    frame_size = int(source_rate * FRAME_DURATION_S)
    with sd.InputStream(
        device=config.MIC_DEVICE,
        samplerate=source_rate,
        channels=1,
        dtype="int16",
        blocksize=frame_size,
    ) as s:
        while True:
            data, _ = s.read(frame_size)
            pcm = data.tobytes()
            loud = rms(pcm) >= THRESHOLD
            if loud and not started:
                started, silence = True, 0.0
                for previous in pre:
                    buf += previous
                buf += pcm
            elif started:
                buf += pcm
                if loud:
                    silence = 0.0
                else:
                    silence += FRAME_DURATION_S
                    if silence >= END_SILENCE_S:
                        return resample_pcm(bytes(buf), source_rate, RATE)
            else:
                pre.append(pcm)
                waited += FRAME_DURATION_S
                if waited >= WAIT_FOR_SPEECH_S:
                    return None


def speak(text: str):
    pcm, rate = wav_to_pcm(synthesize_wav(text, 22050))
    sd.play(np.frombuffer(pcm, dtype=np.int16), rate)
    sd.wait()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    bot = Receptionist()
    print("AI:", GREETING)
    speak(GREETING)
    silent_turns = 0
    empty_turns = 0
    turn = 0
    while True:
        pcm = listen()
        if pcm is None:
            silent_turns += 1
            if silent_turns >= 2:
                break
            speak("హలో, మీరు లైన్‌లో ఉన్నారా?")
            continue
        silent_turns = 0
        peak = max(abs(int(sample)) for sample in np.frombuffer(pcm, dtype=np.int16))
        print(f"[audio] {len(pcm) / 2 / RATE:.1f}s peak={peak}")
        pcm = normalize(pcm)
        turn += 1
        os.makedirs("logs", exist_ok=True)
        with open(f"logs/turn_{turn}.wav", "wb") as audio_file:
            audio_file.write(pcm_to_wav(pcm, RATE))
        try:
            text = transcribe(pcm_to_wav(pcm, RATE))
        except Exception as exc:                      # error handling
            print("STT error:", exc)
            speak("క్షమించండి, సరిగ్గా వినపడలేదు. మళ్లీ చెప్పగలరా?")
            continue
        if not text:
            empty_turns += 1
            if empty_turns >= 3:
                speak("క్షమించండి, సరిగ్గా వినపడటం లేదు. మీ వివరాలు వారికి తెలియజేస్తాను. ధన్యవాదాలు.")
                break
            speak("క్షమించండి, మళ్లీ ఒకసారి చెప్పగలరా?")
            continue
        empty_turns = 0
        print("Heard:", repr(text))
        reply, done = bot.reply(text)
        print("AI:", reply)
        speak(reply)
        if done:
            break
    print("\n--- Extracted enquiry ---")
    print(json.dumps(bot.extract(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
