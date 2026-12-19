import sys

sys.stdout.reconfigure(encoding="utf-8")

from app.stt import transcribe
from app.tts import synthesize_wav

SENTENCES = [
    "నా పేరు రమేష్",
    "నాకు వెడ్డింగ్ డెకరేషన్ మెటీరియల్ అద్దెకు కావాలి",
    "పది పీసులు కావాలి",
    "జనవరి ఇరవై న ఈవెంట్ ఉంది",
    "విజయవాడలో డెలివరీ కావాలి",
]

for sentence in SENTENCES:
    wav = synthesize_wav(sentence, 16000)
    try:
        heard = transcribe(wav)
    except Exception as exc:
        heard = f"ERROR: {exc}"
    print("Said :", sentence)
    print("Heard:", repr(heard), "\n")
