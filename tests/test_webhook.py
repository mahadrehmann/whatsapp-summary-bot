import os
from unittest.mock import MagicMock, call, patch

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("WHATSAPP_TOKEN", "test-token")
os.environ.setdefault("WHATSAPP_PHONE_NUMBER_ID", "123456")
os.environ.setdefault("WHATSAPP_VERIFY_TOKEN", "test-verify-token")
os.environ.setdefault("GEMINI_API_KEY", "test-gemini-key")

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
                                "text": {"body": "Hello, how are you?"},
                            }
                        ],
                    },
                    "field": "messages",
                }
            ],
        }
    ],
}

SUMMARY_REQUEST_PAYLOAD = {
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
                                "id": "wamid.abc456",
                                "timestamp": "1700000100",
                                "type": "text",
                                "text": {"body": "summary"},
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


def test_post_webhook_regular_message_does_not_trigger_summary_flow():
    with (
        patch("app.main.save_message") as mock_save,
        patch("app.main.get_last_summarized_at") as mock_last,
        patch("app.main.summarize_messages") as mock_summarize,
        patch("app.main.send_message") as mock_send,
        patch("app.main.mark_summarized") as mock_mark,
    ):
        response = client.post("/webhook", json=SAMPLE_MESSAGE_PAYLOAD)

    assert response.status_code == 200
    mock_save.assert_called_once_with("15551234567", "Hello, how are you?", 1700000000)
    mock_last.assert_not_called()
    mock_summarize.assert_not_called()
    mock_send.assert_not_called()
    mock_mark.assert_not_called()


def test_post_webhook_summary_triggers_full_flow():
    fake_messages = [
        {"sender": "15551234567", "text": "Hey there", "received_at": 1700000050},
    ]
    with (
        patch("app.main.save_message") as mock_save,
        patch("app.main.get_last_summarized_at", return_value=1700000000) as mock_last,
        patch("app.main.get_messages_for_sender", return_value=fake_messages) as mock_get,
        patch("app.main.summarize_messages", return_value="[FYI] Hey there was sent.") as mock_summarize,
        patch("app.main.send_message") as mock_send,
        patch("app.main.mark_summarized") as mock_mark,
        patch("app.main.time") as mock_time,
    ):
        mock_time.time.return_value = 1700001000
        response = client.post("/webhook", json=SUMMARY_REQUEST_PAYLOAD)

    assert response.status_code == 200
    mock_save.assert_called_once_with("15551234567", "summary", 1700000100)
    mock_last.assert_called_once_with("15551234567")
    mock_get.assert_called_once_with("15551234567", since=1700000000)
    mock_summarize.assert_called_once_with(fake_messages)
    mock_send.assert_called_once_with("15551234567", "[FYI] Hey there was sent.")
    mock_mark.assert_called_once_with("15551234567", 1700001000)


def test_post_webhook_summary_nothing_new_skips_llm():
    with (
        patch("app.main.save_message"),
        patch("app.main.get_last_summarized_at", return_value=1700000000),
        patch("app.main.get_messages_for_sender", return_value=[]),
        patch("app.main.summarize_messages") as mock_summarize,
        patch("app.main.send_message") as mock_send,
        patch("app.main.mark_summarized"),
        patch("app.main.time"),
    ):
        response = client.post("/webhook", json=SUMMARY_REQUEST_PAYLOAD)

    assert response.status_code == 200
    mock_summarize.assert_not_called()
    mock_send.assert_called_once_with("15551234567", "Nothing new since your last summary.")


def test_post_webhook_status_payload():
    response = client.post("/webhook", json=SAMPLE_STATUS_PAYLOAD)
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
