"""Try every input device. Speak continuously while it runs.  python -m app.mic_scan"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np, sounddevice as sd

print("Speak continuously (count in Telugu) while this runs...\n")
for i, d in enumerate(sd.query_devices()):
    if d["max_input_channels"] < 1:
        continue
    rate = int(d["default_samplerate"])
    api = sd.query_hostapis(d["hostapi"])["name"]
    try:
        a = sd.rec(int(2 * rate), samplerate=rate, channels=1, dtype="int16", device=i)
        sd.wait()
        print(f"[{i}] {d['name']} | {api} | {rate} Hz | peak={int(np.abs(a).max())}")
    except Exception as e:
        print(f"[{i}] {d['name']} | {api} | FAILED: {e}")
