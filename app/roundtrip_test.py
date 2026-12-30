"""Sarvam speaks Telugu, then Sarvam listens to it.  python -m app.roundtrip_test"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
from app.stt import transcribe
from app.tts import synthesize_wav

for s in ["నా పేరు రమేష్", "నాకు వెడ్డింగ్ డెకరేషన్ మెటీరియల్ అద్దెకు కావాలి",
          "పది పీసులు కావాలి", "జనవరి ఇరవై న ఈవెంట్ ఉంది", "విజయవాడలో డెలివరీ కావాలి"]:
    try:
        heard = transcribe(synthesize_wav(s, 16000))
    except Exception as e:
        heard = f"ERROR: {e}"
    print("Said :", s, "\nHeard:", repr(heard), "\n")
