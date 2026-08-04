import os

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("WHATSAPP_TOKEN", "test-token")
os.environ.setdefault("WHATSAPP_PHONE_NUMBER_ID", "123456")
os.environ.setdefault("WHATSAPP_VERIFY_TOKEN", "test-verify-token")
os.environ.setdefault("ANTHROPIC_API_KEY", "test-anthropic-key")

from app.main import app  # noqa: E402

client = TestClient(app)

SAMPLE_MESSAGE_PAYLOAD = {
    "object": "whatsapp_business_account",
    "entry": [
        {
            "id": "WHATSAPP_BUSINESS_ACCOUNT_ID",
            "changes": [
                {
                    "value": {
                        "messaging_product": "whatsapp",
                        "metadata": {
                            "display_phone_number": "15550000000",
                            "phone_number_id": "123456",
                        },
                        "contacts": [{"profile": {"name": "Test User"}, "wa_id": "15551234567"}],
                        "messages": [
                            {
                                "from": "15551234567",
                                "id": "wamid.abc123",
                                "timestamp": "1700000000",
                                "type": "text",
                                "text": {"body": "Hello, summarize please"},
                            }
                        ],
                    },
                    "field": "messages",
                }
            ],
        }
    ],
}

SAMPLE_STATUS_PAYLOAD = {
    "object": "whatsapp_business_account",
    "entry": [
        {
            "id": "WHATSAPP_BUSINESS_ACCOUNT_ID",
            "changes": [
                {
                    "value": {
                        "messaging_product": "whatsapp",
                        "metadata": {
                            "display_phone_number": "15550000000",
                            "phone_number_id": "123456",
                        },
                        "statuses": [
                            {
                                "id": "wamid.abc123",
                                "status": "delivered",
                                "timestamp": "1700000001",
                                "recipient_id": "15551234567",
                            }
                        ],
                    },
                    "field": "messages",
                }
            ],
        }
    ],
}


def test_webhook_verification_success():
    response = client.get(
        "/webhook",
        params={
            "hub.mode": "subscribe",
            "hub.verify_token": "test-verify-token",
            "hub.challenge": "challenge_string_abc",
        },
    )
    assert response.status_code == 200
    assert response.text == "challenge_string_abc"


def test_webhook_verification_wrong_token():
    response = client.get(
        "/webhook",
        params={
            "hub.mode": "subscribe",
            "hub.verify_token": "wrong-token",
            "hub.challenge": "challenge_string_abc",
        },
    )
    assert response.status_code == 403


def test_post_webhook_message_payload():
    response = client.post("/webhook", json=SAMPLE_MESSAGE_PAYLOAD)
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_post_webhook_status_payload():
    response = client.post("/webhook", json=SAMPLE_STATUS_PAYLOAD)
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
