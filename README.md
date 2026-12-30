# MyAI Call Assistant – Telugu AI Phone Receptionist

## Setup (once)
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env      # then fill in the keys
```

## Run each phase in order (finish one before the next)
| Phase | Command | Success looks like |
|---|---|---|
| 1 | `uvicorn app.main:app --reload` | Browser at http://127.0.0.1:8000 shows the message |
| 2 | `python -m app.chat_cli` | You chat in Telugu by typing; JSON enquiry printed at end |
| 3 | `python -m app.stt_test` | Your spoken Telugu printed as text |
| 4 | `python -m app.tts_test` | Telugu greeting plays on speakers |
| 5 | `python -m app.voice_local` | Full spoken conversation (use headphones) |
| 6 | see below | Real phone call answered |
| 7 | already in `brain.py` (`extract`) | Test with 10 sample chats |
| 8-10 | see below | Sheet row + WhatsApp message per call |

Tests: `pytest`

## Phase 6 – Telephony (Exotel)
1. Deploy or tunnel the app: `ngrok http 8000` gives `https://xxxx.ngrok-free.app`.
2. In Exotel, build a call flow with the **Voicebot / Stream applet** and set the WebSocket URL to  
   `wss://xxxx.ngrok-free.app/ws/exotel?token=YOUR_WS_TOKEN&sample-rate=8000`
3. Call your Exotel number. Watch the terminal logs.
Exotel's event format and AgentStream/Voicebot access depend on your account: confirm against
https://developer.exotel.com/ and adjust `app/main.py` if field names differ.

## Phases 8-10 – Make.com, Google Sheets, WhatsApp
1. Make.com: new scenario -> **Webhooks > Custom webhook**. Copy its URL to `MAKE_WEBHOOK_URL`.
   Create an API key for the webhook and put it in `WEBHOOK_SECRET`.
2. Run one test call (or `POST /test/chat` + the CLI) so Make learns the data structure.
3. Add **Google Sheets > Search Rows** on `call_id` (stops duplicates), a Router, then
   **Add a Row** if not found. Columns: created_at, call_id, caller_name, caller_phone, language,
   call_purpose, requirement, product_name, purchase_or_rental, quantity, event_date, location,
   estimated_budget, additional_requirements, call_summary, follow_up_status.
4. Add **WhatsApp Business Cloud > Send a Template Message** to your number. Template body example:
   `New enquiry: {{1}} ({{2}}). {{3}}, {{4}}, qty {{5}}, date {{6}}, {{7}}. Summary: {{8}}`
   (business-initiated messages need an approved template).

## Phase 11 – Vi forwarding
Dial `**61*<ExotelNumber>*11*20#` for no-answer forwarding (20 s), `**67*<number>#` for busy,
`##61#` to cancel. Confirm with Vi support that forwarding to your Exotel number works.

## Phase 12 – Deployment checklist
Cloud VM (HTTPS + wss via Caddy/nginx), keys in environment variables, log rotation, backups of the
Sheet, delete transcripts after N days, add uptime monitoring.

## Known limits of this first version
- No barge-in: the AI ignores the caller while it speaks.
- Energy-based silence detection (tune `threshold` in `telephony.py` / `voice_local.py`).
- Prices are deliberately never quoted; add a knowledge base to `SYSTEM_PROMPT` when you have real data.
