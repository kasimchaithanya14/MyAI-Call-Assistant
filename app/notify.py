"""Phase 8-10: send the finished call record to the Make.com webhook.
Make then writes to Google Sheets and sends the WhatsApp message."""
import logging

import requests

from app import config

log = logging.getLogger("notify")


def send_call_record(record: dict) -> bool:
    if not config.MAKE_WEBHOOK_URL:
        log.warning("MAKE_WEBHOOK_URL not set; record not sent: %s", record.get("call_id"))
        return False
    headers = {"x-make-apikey": config.WEBHOOK_SECRET} if config.WEBHOOK_SECRET else {}
    for attempt in range(3):
        try:
            r = requests.post(config.MAKE_WEBHOOK_URL, json=record, headers=headers, timeout=15)
            if r.status_code < 300:
                return True
            log.error("Make webhook %s: %s", r.status_code, r.text[:200])
        except requests.RequestException as exc:
            log.error("Make webhook attempt %d failed: %s", attempt + 1, exc)
    return False
