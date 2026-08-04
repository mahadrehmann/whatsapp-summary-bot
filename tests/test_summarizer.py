import os
from unittest.mock import MagicMock, patch

import pytest

os.environ.setdefault("WHATSAPP_TOKEN", "test-token")
os.environ.setdefault("WHATSAPP_PHONE_NUMBER_ID", "123456")
os.environ.setdefault("WHATSAPP_VERIFY_TOKEN", "test-verify-token")
os.environ.setdefault("GEMINI_API_KEY", "test-gemini-key")

from app.summarizer import summarize_messages

SAMPLE_MESSAGES = [
    {"sender": "15551234567", "text": "Hey, can you summarize our chat?", "received_at": 1700000000},
    {"sender": "15557654321", "text": "Sure, I'll get on that.", "received_at": 1700000060},
    {"sender": "15551234567", "text": "Thanks!", "received_at": 1700000120},
]


def test_empty_messages_returns_fixed_string():
    result = summarize_messages([])
    assert result == "No messages to summarize."


def test_empty_messages_does_not_call_api():
    with patch("app.summarizer.genai.Client") as mock_client_cls:
        summarize_messages([])
        mock_client_cls.assert_not_called()


def test_non_empty_messages_calls_api_and_returns_text():
    mock_response = MagicMock()
    mock_response.text = "The users discussed summarizing their chat and one agreed to do it."

    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = mock_response

    with patch("app.summarizer.genai.Client", return_value=mock_client):
        result = summarize_messages(SAMPLE_MESSAGES)

    assert result == "The users discussed summarizing their chat and one agreed to do it."
    mock_client.models.generate_content.assert_called_once()


def test_transcript_formatting_includes_sender_and_text():
    mock_response = MagicMock()
    mock_response.text = "Summary."

    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = mock_response

    with patch("app.summarizer.genai.Client", return_value=mock_client):
        summarize_messages(SAMPLE_MESSAGES)

    call_kwargs = mock_client.models.generate_content.call_args.kwargs
    contents = call_kwargs["contents"]
    assert "15551234567" in contents
    assert "Hey, can you summarize our chat?" in contents
    assert "15557654321" in contents
    assert "Sure, I'll get on that." in contents
