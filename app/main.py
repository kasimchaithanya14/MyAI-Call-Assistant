"""FastAPI backend.
- GET  /                 health check
- POST /test/chat        text test endpoint for the brain
- WS   /ws/exotel        Exotel Voicebot stream (Phase 6)
Run:  uvicorn app.main:app --reload
"""
import asyncio
import base64
import json
import logging
import time
import uuid

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from pydantic import BaseModel

from app import config
from app.audio_utils import chunks, duration_s
from app.brain import GREETING, Receptionist
from app.notify import send_call_record
from app.stt import transcribe
from app.telephony import UtteranceDetector
from app.tts import synthesize_pcm

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
log = logging.getLogger("main")

app = FastAPI(title="MyAI Call Assistant")
_test_sessions: dict[str, Receptionist] = {}
_greeting_cache: dict[int, bytes] = {}


@app.get("/")
def home():
    return {"message": "MyAI Call Assistant is running"}


class ChatIn(BaseModel):
    session_id: str
    text: str


@app.post("/test/chat")
def test_chat(body: ChatIn):
    bot = _test_sessions.setdefault(body.session_id, Receptionist())
    reply, done = bot.reply(body.text)
    return {"reply": reply, "finished": done}


async def _send_audio(ws: WebSocket, stream_sid: str, pcm: bytes, rate: int):
    # Exotel expects chunks that are multiples of 320 bytes; 3200 bytes = 100 ms @ 16 kHz mono
    for part in chunks(pcm, 3200):
        part = part[: len(part) - (len(part) % 320)] or part
        await ws.send_text(json.dumps({
            "event": "media",
            "stream_sid": stream_sid,
            "media": {"payload": base64.b64encode(part).decode()},
        }))


@app.websocket("/ws/exotel")
async def exotel_ws(ws: WebSocket):
    if config.WS_TOKEN and ws.query_params.get("token") != config.WS_TOKEN:
        await ws.close(code=1008)
        return
    await ws.accept()

    rate = int(ws.query_params.get("sample-rate", config.SAMPLE_RATE))
    call_id = str(uuid.uuid4())
    caller_number = ws.query_params.get("from", "Not Provided")
    stream_sid = ""
    bot = Receptionist()
    vad = UtteranceDetector(rate)
    mute_until = 0.0          # ignore caller audio while the AI is speaking (echo / self-hearing)
    finished = False
    busy = False
    log.info("call %s connected (rate=%s)", call_id, rate)

    async def say(text: str):
        nonlocal mute_until
        pcm = await asyncio.to_thread(synthesize_pcm, text, rate)
        mute_until = time.monotonic() + duration_s(pcm, rate) + 0.3
        await _send_audio(ws, stream_sid, pcm, rate)
        return duration_s(pcm, rate)

    async def handle_utterance(pcm: bytes):
        nonlocal busy, finished
        busy = True
        try:
            from app.audio_utils import pcm_to_wav
            text = await asyncio.to_thread(transcribe, pcm_to_wav(pcm, rate))
            if not text:
                await say("క్షమించండి, మళ్లీ ఒకసారి చెప్పగలరా?")
                return
            log.info("call %s caller: %s", call_id, text)
            reply, done = await asyncio.to_thread(bot.reply, text)
            log.info("call %s ai: %s", call_id, reply)
            secs = await say(reply)
            if done:
                finished = True
                await asyncio.sleep(secs + 0.5)
                await ws.close()
        except Exception:
            log.exception("call %s turn failed", call_id)
            try:
                await say("క్షమించండి, చిన్న సాంకేతిక సమస్య వచ్చింది. దయచేసి మళ్లీ చెప్పండి.")
            except Exception:
                pass
        finally:
            busy = False

    try:
        while True:
            raw = await ws.receive_text()
            msg = json.loads(raw)
            event = msg.get("event")

            if event == "connected":
                continue
            if event == "start":
                start = msg.get("start", {})
                stream_sid = msg.get("stream_sid") or start.get("stream_sid", "")
                caller_number = start.get("from") or msg.get("from") or caller_number
                if rate not in _greeting_cache:
                    _greeting_cache[rate] = await asyncio.to_thread(synthesize_pcm, GREETING, rate)
                g = _greeting_cache[rate]
                mute_until = time.monotonic() + duration_s(g, rate) + 0.3
                await _send_audio(ws, stream_sid, g, rate)
            elif event == "media":
                if busy or time.monotonic() < mute_until:
                    continue
                pcm = base64.b64decode(msg["media"]["payload"])
                utt = vad.feed(pcm)
                if utt:
                    asyncio.create_task(handle_utterance(utt))
            elif event == "stop":
                break
    except (WebSocketDisconnect, RuntimeError):
        pass
    finally:
        log.info("call %s ended", call_id)
        if len(bot.transcript) > 1:   # at least one caller turn happened
            record = await asyncio.to_thread(bot.extract)
            record["call_id"] = call_id
            record["caller_phone"] = caller_number
            ok = await asyncio.to_thread(send_call_record, record)
            log.info("call %s record sent=%s", call_id, ok)
