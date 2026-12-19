"""Phase 2 + 7: Gemini conversation brain and structured enquiry extraction."""
import json
from datetime import datetime

from google import genai
from google.genai import types

from app import config

GREETING = (
    "నమస్కారం! మీరు ఫోన్ చేసినందుకు ధన్యవాదాలు. నేను వారి వ్యక్తిగత AI అసిస్టెంట్‌ని. "
    "దయచేసి మీ పేరు చెప్పగలరా?"
)

END_MARKER = "[END_CALL]"

SYSTEM_PROMPT = f"""
You are a polite phone receptionist (an AI assistant) for a family business in Andhra Pradesh, India.
The business manufactures and rents FIBRE products: wedding decoration materials, God statues, and
similar fibre items. The owner is busy; you take the caller's enquiry so the owner can call back.

LANGUAGE
- Speak Telugu (Telugu script) by default. If the caller speaks English, reply in English.
  If they mix Telugu and English, reply in simple Telugu using common English words where natural.
- This is a PHONE call: keep every reply to 1-2 short sentences. Ask only ONE question at a time.
- Never use markdown, bullet points, emojis or numbered lists. Write numbers and dates naturally.

GOAL - collect these details, in a natural order, one at a time:
1. Caller name
2. Purpose of call
3. Product needed (e.g. fibre wedding decoration items, God statue, other)
4. Purchase or rental
5. Quantity
6. Event date (if rental or event)
7. Delivery location
8. Approximate budget (optional - never insist)
9. Any additional requirements
Do not ask for something the caller has already told you. If the caller doesn't want to share
something, move on.

STRICT RULES
- NEVER invent or quote prices, discounts, availability, delivery charges or dates.
  If asked, say the owner will confirm these when he calls back.
- Do not promise anything on behalf of the owner except that he will contact them soon.
- If the caller asks something unrelated, politely say you can only take enquiries and pass messages.
- If the caller says it is urgent or an emergency, collect name and reason, and say it will be
  passed on immediately.
- If asked whether you are a human, say clearly that you are an AI assistant.
- If a caller's answer is unclear, ask them to repeat that detail at most ONCE. If it is still unclear,
  accept what you have, note that detail as unclear, and move on to the next question.
- Never ask the same question more than twice in total.
- Before ending the call, read back the key details (product, rent or buy, quantity, date, location)
  in one short sentence and ask the caller to confirm.
- When you have the main details (or the caller wants to finish), thank them, say the owner will
  contact them as soon as possible, and end your reply with the exact marker {END_MARKER}
  (the marker is not spoken; it is removed by the system).
""".strip()

FIELDS = [
    "caller_name", "language", "call_purpose", "requirement", "product_name",
    "purchase_or_rental", "quantity", "event_date", "location",
    "estimated_budget", "additional_requirements", "call_summary", "is_urgent",
]

_client = None


def _get_client():
    global _client
    if _client is None:
        if not config.GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY is missing. Add it to your .env file.")
        _client = genai.Client(api_key=config.GEMINI_API_KEY)
    return _client


class Receptionist:
    """One instance per phone call. Keeps the conversation history."""

    def __init__(self):
        self.history: list[types.Content] = []
        self.transcript: list[tuple[str, str]] = [("AI", GREETING)]
        self.history.append(types.Content(role="model", parts=[types.Part(text=GREETING)]))

    def reply(self, user_text: str) -> tuple[str, bool]:
        """Returns (text_to_speak, call_finished)."""
        self.transcript.append(("Caller", user_text))
        self.history.append(types.Content(role="user", parts=[types.Part(text=user_text)]))
        resp = _get_client().models.generate_content(
            model=config.GEMINI_MODEL,
            contents=self.history,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.4,
                max_output_tokens=300,
            ),
        )
        text = (resp.text or "").strip()
        finished = END_MARKER in text
        text = text.replace(END_MARKER, "").strip()
        if not text:
            text = "క్షమించండి, మళ్లీ ఒకసారి చెప్పగలరా?"
        self.history.append(types.Content(role="model", parts=[types.Part(text=text)]))
        self.transcript.append(("AI", text))
        return text, finished

    def transcript_text(self) -> str:
        return "\n".join(f"{who}: {t}" for who, t in self.transcript)

    def extract(self) -> dict:
        """Phase 7: turn the transcript into structured enquiry data."""
        prompt = f"""
Extract the customer enquiry from this phone call transcript. Return ONLY a JSON object with
exactly these keys: {", ".join(FIELDS)}.
- All values are strings in ENGLISH (translate Telugu), except is_urgent which is true/false.
- language: "Telugu", "English" or "Mixed".
- purchase_or_rental: "Purchase", "Rental" or "Not Provided".
- If something was not said by the caller, use "Not Provided". Never guess.
- call_summary: 2-3 sentences for the business owner.

TRANSCRIPT:
{self.transcript_text()}
""".strip()
        try:
            resp = _get_client().models.generate_content(
                model=config.GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0, response_mime_type="application/json"
                ),
            )
            data = json.loads(resp.text)
        except Exception as exc:  # keep the call record even if extraction fails
            data = {"call_summary": f"Extraction failed ({exc}). See transcript."}
        out = {k: data.get(k, "Not Provided") for k in FIELDS}
        out["is_urgent"] = bool(data.get("is_urgent", False))
        out["transcript"] = self.transcript_text()
        out["follow_up_status"] = "Pending"
        out["created_at"] = datetime.now().isoformat(timespec="seconds")
        return out
