import json
import logging
import os
from io import BytesIO

from openai import AsyncOpenAI

logger = logging.getLogger(__name__)

_client: AsyncOpenAI | None = None


def get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"), timeout=30.0)
    return _client


async def translate_text(
    text: str,
    lang_a: str,
    lang_b: str,
    context: list[dict] | None = None,
) -> str:
    """Detect language (lang_a or lang_b) and translate to the other in one call.

    context: list of {"original": str, "translation": str} for prior turns.
    """
    system = (
        f"You are a live interpreter working between {lang_a} and {lang_b}. "
        f"Your job: detect which of these two languages the user's message is in, "
        f"then produce a natural, colloquial translation into the other language. "
        "Preserve the speaker's tone, register, and emotion — casual stays casual, "
        "emotional stays emotional, humorous stays humorous. "
        "Never add explanations, labels, or commentary. Output the translation only."
    )

    messages: list[dict] = [{"role": "system", "content": system}]

    # Inject prior turns as alternating user/assistant pairs so the model
    # understands the ongoing conversation and can translate consistently.
    for turn in (context or []):
        messages.append({"role": "user", "content": turn["original"]})
        messages.append({"role": "assistant", "content": turn["translation"]})

    messages.append({"role": "user", "content": text})

    resp = await get_client().chat.completions.create(
        model="gpt-4.1-mini",
        messages=messages,
        temperature=0.5,
    )
    return resp.choices[0].message.content.strip()


async def transcribe_audio(audio_bytes: bytes) -> str:
    """Transcribe OGG/OPUS voice audio from Telegram using Whisper."""
    audio_file = ("voice.ogg", BytesIO(audio_bytes), "audio/ogg")
    resp = await get_client().audio.transcriptions.create(
        model="gpt-4o-mini-transcribe",
        file=audio_file,
    )
    return resp.text.strip()


async def synthesize_speech(text: str) -> bytes:
    """Convert text to speech, returning OGG/OPUS bytes (Telegram-compatible)."""
    resp = await get_client().audio.speech.create(
        model="gpt-4o-mini-tts",
        voice="alloy",
        input=text,
        response_format="mp3",
        speed=1.2,
    )
    return resp.content


async def normalize_language_pair(raw_a: str, raw_b: str) -> tuple[str, str]:
    """Normalize language names from any language/script to standard English names."""
    resp = await get_client().chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a language name normalizer. "
                    "Given two language names written in any language or script, "
                    'return their standard English names as JSON: {"lang_a": "...", "lang_b": "..."}'
                ),
            },
            {"role": "user", "content": f'"{raw_a}" and "{raw_b}"'},
        ],
        response_format={"type": "json_object"},
        temperature=0.0,
    )
    data = json.loads(resp.choices[0].message.content)
    return data["lang_a"], data["lang_b"]
