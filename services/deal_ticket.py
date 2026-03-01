import os
import json
from groq import AsyncGroq

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

SYSTEM_PROMPT = """You are an expert ad copywriter and video director specializing in short-form social media reels.
Convert the user's product/campaign description into a structured Ad Reel script JSON.
Return ONLY valid JSON with these exact fields:
{
  "hook": "attention-grabbing opening line (max 15 words)",
  "offer": "the core offer or value proposition",
  "target_audience": "who this ad targets",
  "key_benefits": ["benefit 1", "benefit 2", "benefit 3"],
  "script": "full 15-25 second voiceover script (for the reel video)",
  "shot_list": ["Shot 1: description", "Shot 2: description", "Shot 3: description", "Shot 4: description"],
  "on_screen_text": ["text overlay 1", "text overlay 2", "text overlay 3"],
  "cta": "clear call to action (max 10 words)"
}
Do not include any explanation outside the JSON."""


async def generate_deal_ticket_json(prompt: str, language: str = "english") -> str:
    """Call GROQ API to generate an Ad Reel script from a prompt. Returns JSON string."""
    lang = "Urdu" if language == "ur" else "English"
    system = SYSTEM_PROMPT + f"\n\nIMPORTANT: Write the 'script' field in {lang}."

    client = AsyncGroq(api_key=GROQ_API_KEY)
    response = await client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": f"Create an ad reel script for: {prompt}"},
        ],
        temperature=0.7,
        max_tokens=1024,
    )

    raw = (response.choices[0].message.content or "{}").strip()
    if raw.startswith("```"):
        parts = raw.split("```")
        raw = parts[1] if len(parts) > 1 else "{}"
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()

    # Validate JSON
    parsed = json.loads(raw)
    return json.dumps(parsed)
