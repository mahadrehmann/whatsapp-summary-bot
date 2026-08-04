from google import genai
from google.genai import types

from app.config import settings

MODEL = "gemini-2.5-flash"

SYSTEM_INSTRUCTION = (
    "You are a concise conversation summarizer. "
    "Given a WhatsApp message transcript, summarize the conversation naturally and briefly — "
    "2 to 4 points for typical volumes, more only if there is genuinely a lot of distinct content. "
    "Prefix each distinct point with a short bracketed label that captures its nature or urgency, "
    "chosen naturally to fit the message — for example: [URGENT], [Lunch Reminder], [Vacation Plan], [FYI]. "
    "Do not use a fixed label set; pick whatever fits best. "
    "Focus on what was discussed, decided, or requested. Do not editorialize."
)


def summarize_messages(messages: list[dict]) -> str:
    if not messages:
        return "No messages to summarize."

    transcript_lines = [
        f"[{msg['received_at']}] {msg['sender']}: {msg['text']}"
        for msg in messages
    ]
    transcript = "\n".join(transcript_lines)
    prompt = f"Summarize the following conversation:\n\n{transcript}"

    client = genai.Client(api_key=settings.GEMINI_API_KEY)
    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(system_instruction=SYSTEM_INSTRUCTION),
    )
    return response.text
