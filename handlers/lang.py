import logging
import re

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from services.ai_client import normalize_language_pair
from services.language_store import set_pair

logger = logging.getLogger(__name__)
router = Router()


def _parse_lang_arg(text: str) -> tuple[str, str] | None:
    """Parse '/lang lang1-lang2' into (lang1, lang2). Handles -, –, — separators."""
    raw = (text or "").removeprefix("/lang").strip()
    m = re.match(r"^(.+?)\s*[-–—]\s*(.+)$", raw)
    if not m:
        return None
    a, b = m.group(1).strip(), m.group(2).strip()
    return (a, b) if a and b else None


@router.message(Command("lang"))
async def cmd_lang(message: Message) -> None:
    pair = _parse_lang_arg(message.text or "")
    if pair is None:
        await message.answer(
            "Использование: /lang <язык1>-<язык2>\n"
            "Примеры:\n"
            "  /lang русский-английский\n"
            "  /lang español-français\n"
            "  /lang chinese-japanese"
        )
        return

    try:
        lang_a, lang_b = await normalize_language_pair(*pair)
    except Exception:
        logger.exception("Language normalization failed for: %s", pair)
        await message.answer("Не удалось распознать названия языков. Попробуйте ещё раз.")
        return

    set_pair(message.from_user.id, lang_a, lang_b)
    await message.answer(f"Пара для перевода установлена: {lang_a} ↔ {lang_b}")


@router.message(Command("ru_en"))
async def cmd_ru_en(message: Message) -> None:
    set_pair(message.from_user.id, "Russian", "English")
    await message.answer("Пара для перевода установлена: Russian ↔ English")


@router.message(Command("ru_gr"))
async def cmd_ru_gr(message: Message) -> None:
    set_pair(message.from_user.id, "Russian", "Greek")
    await message.answer("Пара для перевода установлена: Russian ↔ Greek")
