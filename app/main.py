import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Query, Request, Response

from app.config import settings
from app.db import get_last_summarized_at, get_messages_for_sender, init_db, mark_summarized, save_message
from app.summarizer import summarize_messages
from app.whatsapp_client import send_message

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/")
def health_check():
    return {"status": "ok"}


@app.get("/webhook")
def verify_webhook(
    hub_mode: str = Query(None, alias="hub.mode"),
    hub_verify_token: str = Query(None, alias="hub.verify_token"),
    hub_challenge: str = Query(None, alias="hub.challenge"),
):
    if hub_mode == "subscribe" and hub_verify_token == settings.WHATSAPP_VERIFY_TOKEN:
        return Response(content=hub_challenge, media_type="text/plain", status_code=200)
    return Response(status_code=403)


@app.post("/webhook")
async def receive_webhook(request: Request):
    payload = await request.json()

    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})
            messages = value.get("messages")
            if not messages:
                continue
            for message in messages:
                sender = message.get("from")
                timestamp = message.get("timestamp")
                text = message.get("text", {}).get("body")
                if text is None:
                    continue

                logger.info(
                    "Message received | from=%s timestamp=%s text=%r",
                    sender,
                    timestamp,
                    text,
                )
                save_message(sender, text, int(timestamp))

                if text.strip().lower() == "summary":
                    last_at = get_last_summarized_at(sender)
                    unread = get_messages_for_sender(sender, since=last_at)
                    if not unread:
                        reply = "Nothing new since your last summary."
                    else:
                        reply = summarize_messages(unread)
                    send_message(sender, reply)
                    mark_summarized(sender, int(time.time()))

    return {"status": "ok"}
