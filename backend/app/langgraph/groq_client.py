"""
Thin wrapper around the Groq API used by every LangGraph node that needs
an LLM call. Centralizing this makes it easy to swap models or add
retry/logging in one place.
"""
import json
import re
from groq import Groq

from app.config import settings

_client = Groq(api_key=settings.GROQ_API_KEY)


def call_groq_json(prompt: str, model: str = None) -> dict:
    """
    Send a prompt to Groq and parse the response as JSON.
    Strips markdown code fences if the model wraps its JSON in them,
    since smaller models occasionally do this despite instructions.
    """
    response = _client.chat.completions.create(
        model=model or settings.GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,  # low temperature: we want consistent structured output, not creativity
    )
    raw = response.choices[0].message.content.strip()

    # Strip ```json ... ``` or ``` ... ``` fences if present
    fence_match = re.search(r"```(?:json)?\s*(.*?)```", raw, re.DOTALL)
    if fence_match:
        raw = fence_match.group(1).strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # Last resort: try to grab the first {...} block in the text
        brace_match = re.search(r"\{.*\}", raw, re.DOTALL)
        if brace_match:
            return json.loads(brace_match.group(0))
        raise ValueError(f"Groq did not return valid JSON. Raw response: {raw[:500]}")


def call_groq_text(prompt: str, model: str = None) -> str:
    """Send a prompt to Groq and return the plain text response."""
    response = _client.chat.completions.create(
        model=model or settings.GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4,
    )
    return response.choices[0].message.content.strip()
