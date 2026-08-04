# whatsapp-summary-bot

A WhatsApp Business Cloud API bot that summarizes message threads on request. Built with FastAPI and the Anthropic API, this is a portfolio project for exploring agentic AI patterns — specifically how an LLM can act as the reasoning layer in a real-time messaging workflow.

**Status: early development**

## Local Development Setup

1. Copy `.env.example` to `.env` and fill in your credentials.
2. Create and activate a virtual environment: `python -m venv .venv && source .venv/bin/activate`
3. Install dependencies: `pip install -r requirements.txt`
4. Expose your local server with a tunnel (e.g. `ngrok http 8000`) to get a public HTTPS URL.
5. In the Meta Developer Portal, go to your app > WhatsApp > Configuration and set the Callback URL to `https://<your-tunnel>/webhook` with your `WHATSAPP_VERIFY_TOKEN`.
6. Start the server: `uvicorn app.main:app --reload`

**WABA subscription gotcha:** After registering the Callback URL, the WhatsApp Business Account (WABA) must also be explicitly subscribed to your app. Without this, real messages silently fail to reach the webhook — but Meta's "Test" button in the dashboard still works, because it bypasses the subscription check and sends payloads directly. This makes it easy to think the webhook is working when it isn't.

To check and fix this:

1. Go to [Graph API Explorer](https://developers.facebook.com/tools/explorer).
2. Select your app from the Meta App dropdown.
3. Generate an access token with the `whatsapp_business_management` permission.
4. Run `GET /{WABA_ID}/subscribed_apps` — if your app is not listed, it is not subscribed.
5. Switch the method to `POST` and run the same path to subscribe your app to the WABA.
