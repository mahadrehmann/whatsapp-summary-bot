import os
from unittest.mock import MagicMock, patch

import pytest

os.environ.setdefault("WHATSAPP_TOKEN", "test-token")
os.environ.setdefault("WHATSAPP_PHONE_NUMBER_ID", "123456")
os.environ.setdefault("WHATSAPP_VERIFY_TOKEN", "test-verify-token")
os.environ.setdefault("GEMINI_API_KEY", "test-gemini-key")

from app.whatsapp_client import send_message


def _mock_response(status_code: int, text: str = "") -> MagicMock:
    r = MagicMock()
    r.status_code = status_code
    r.text = text
    return r


def test_send_message_posts_correct_url_headers_payload():
    with patch("app.whatsapp_client.httpx.post", return_value=_mock_response(200)) as mock_post:
        send_message("15551234567", "Hello!")

    mock_post.assert_called_once()
    call_kwargs = mock_post.call_args

    url = call_kwargs.args[0] if call_kwargs.args else call_kwargs.kwargs.get("url") or call_kwargs.args[0]
    # positional first arg
    assert "123456" in mock_post.call_args.args[0]
    assert "graph.facebook.com" in mock_post.call_args.args[0]

    headers = mock_post.call_args.kwargs["headers"]
    assert headers["Authorization"] == "Bearer test-token"

    body = mock_post.call_args.kwargs["json"]
    assert body["to"] == "15551234567"
    assert body["type"] == "text"
    assert body["text"]["body"] == "Hello!"
    assert body["messaging_product"] == "whatsapp"


def test_send_message_raises_on_non_200():
    with patch("app.whatsapp_client.httpx.post", return_value=_mock_response(400, '{"error": "bad request"}')):
        with pytest.raises(RuntimeError, match="400"):
            send_message("15551234567", "Hello!")
