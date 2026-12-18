"""Phase 2 test: text-only receptionist.   Run:  python -m app.chat_cli"""
from app.brain import GREETING, Receptionist
import json

bot = Receptionist()
print("AI:", GREETING)
while True:
    try:
        text = input("You: ").strip()
    except (EOFError, KeyboardInterrupt):
        break
    if not text:
        continue
    reply, done = bot.reply(text)
    print("AI:", reply)
    if done:
        break
print("\n--- Extracted enquiry ---")
print(json.dumps(bot.extract(), ensure_ascii=False, indent=2))
