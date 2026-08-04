# whatsapp-summary-bot

A WhatsApp bot that summarizes your unread messages on request. When you text "summary" to the bot's number, it fetches everything you've sent since your last summary request, runs it through an LLM, and replies with a labeled breakdown — each point tagged by its nature or urgency (e.g. `[URGENT]`, `[Lunch Plan]`, `[FYI]`). Built with FastAPI and the Gemini API as a portfolio project exploring agentic AI patterns — specifically using an LLM as the reasoning layer inside a real messaging workflow, as part of a week of application-layer agentic AI projects.

## How it works

1. Someone messages the bot's WhatsApp number. The message is received via a webhook and saved to a local SQLite database.
2. When that person texts "summary", the bot fetches all their messages since the last time they requested a summary.
3. Those messages are formatted as a transcript and sent to Gemini, which produces a concise labeled summary.
4. The summary is sent back to the user via the WhatsApp Cloud API.

If nothing has come in since the last summary, the bot replies with "Nothing new since your last summary." and skips the LLM call.

## Local Development Setup

**Prerequisites:** Python 3.12+, a Meta Developer account with a WhatsApp Business app set up, a Gemini API key.

**1. Clone and install**

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**2. Configure environment**

```bash
cp .env.example .env
```

Fill in `.env`:

- `WHATSAPP_TOKEN` — temporary access token from Meta Developer Portal > your app > WhatsApp > API Setup
- `WHATSAPP_PHONE_NUMBER_ID` — from the same page
- `WHATSAPP_VERIFY_TOKEN` — a string you choose; you'll enter it again when registering the webhook
- `GEMINI_API_KEY` — from [Google AI Studio](https://aistudio.google.com/apikey)
- `DATABASE_PATH` — leave as `data/messages.db` unless you have a reason to change it

**3. Start the server**

```bash
uvicorn app.main:app --reload
```

**4. Expose it with ngrok**

```bash
ngrok http 8000
```

Copy the HTTPS forwarding URL (e.g. `https://abc123.ngrok-free.app`).

**5. Register the webhook**

In the Meta Developer Portal, go to your app > WhatsApp > Configuration:

- Set Callback URL to `https://<your-ngrok-url>/webhook`
- Set Verify Token to the value of `WHATSAPP_VERIFY_TOKEN` from your `.env`
- Click Verify and Save
- Under Webhook Fields, subscribe to the `messages` field

**6. Subscribe your WABA to the app**

This step is easy to miss. After registering the Callback URL, the WhatsApp Business Account (WABA) must also be explicitly subscribed to your app. Without this, real messages silently fail to reach the webhook — but Meta's "Test" button in the dashboard still works, because it bypasses the subscription check and sends payloads directly.

To check and fix:

1. Go to [Graph API Explorer](https://developers.facebook.com/tools/explorer)
2. Select your app from the Meta App dropdown
3. Generate an access token with the `whatsapp_business_management` permission
4. Run `GET /{WABA_ID}/subscribed_apps` — if your app is not listed, it is not subscribed
5. Switch the method to `POST` and run the same path to subscribe

## Known Limitations

- **Test number restrictions.** The WhatsApp test number provided by Meta only works with phone numbers that have been manually added and verified in the Meta Developer Portal. It is not possible to message arbitrary numbers until the app goes through Meta's review and approval process.
- **Short-lived access tokens.** The token generated in the Developer Portal expires after a few hours. For anything beyond a quick test session, it needs to be replaced with a permanent token via a System User in Meta Business Manager.
- **Not a deployed service.** This runs locally over an ngrok tunnel. There is no persistent server, no TLS certificate, and the ngrok URL changes every time unless you're on a paid plan. This is intentional for a development/portfolio context.
