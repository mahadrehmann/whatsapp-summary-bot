import logging

import httpx

from app.config import settings

logger = logging.getLogger(__name__)

_MESSAGES_URL = (
    "https://graph.facebook.com/v21.0/{phone_number_id}/messages"
)


def send_message(to: str, text: str) -> None:
    url = _MESSAGES_URL.format(phone_number_id=settings.WHATSAPP_PHONE_NUMBER_ID)
    headers = {
        "Authorization": f"Bearer {settings.WHATSAPP_TOKEN}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": text},
    }
    response = httpx.post(url, headers=headers, json=payload)
    if response.status_code != 200:
        logger.error("WhatsApp send failed | status=%s body=%s", response.status_code, response.text)
        raise RuntimeError(f"WhatsApp API error {response.status_code}: {response.text}")
