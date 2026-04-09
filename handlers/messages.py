import logging
from io import BytesIO

from aiogram import Bot, F, Router
from aiogram.enums import ContentType
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.types import BufferedInputFile, Message

from services.ai_client import synthesize_speech, transcribe_audio, translate_text
from services.language_store import add_to_context, get_context, get_pair, reset_context

logger = logging.getLogger(__name__)
router = Router()


async def _send_voice(message: Message, audio: bytes) -> None:
    try:
        await message.answer_voice(BufferedInputFile(audio, filename="voice.mp3"))
    except TelegramBadRequest as e:
        if "VOICE_MESSAGES_FORBIDDEN" in str(e):
            await message.answer_document(BufferedInputFile(audio, filename="translation.mp3"))
        else:
            raise


async def _send_tts(message: Message, translation: str) -> None:
    try:
        audio = await synthesize_speech(translation)
        await _send_voice(message, audio)
    except Exception:
        logger.exception("TTS failed, skipping voice reply")


@router.message(Command("reset"))
async def cmd_reset(message: Message) -> None:
    reset_context(message.from_user.id)
    await message.answer("Контекст сброшен.")


@router.message(F.text & ~F.text.startswith("/"))
async def handle_text(message: Message) -> None:
    user_id = message.from_user.id
    pair = get_pair(user_id)
    ctx = get_context(user_id)
    try:
        translation = await translate_text(message.text, pair.lang_a, pair.lang_b, ctx)
    except Exception:
        logger.exception("Translation failed")
        await message.answer("Ошибка перевода. Попробуйте ещё раз.")
        return
    add_to_context(user_id, message.text, translation)
    await message.answer(translation)
    await _send_tts(message, translation)


@router.message(F.content_type == ContentType.VOICE)
async def handle_voice(message: Message, bot: Bot) -> None:
    user_id = message.from_user.id
    pair = get_pair(user_id)

    file = await bot.get_file(message.voice.file_id)
    buf = BytesIO()
    await bot.download(file, destination=buf)

    try:
        transcription = await transcribe_audio(buf.getvalue())
    except Exception:
        logger.exception("STT failed")
        await message.answer("Не удалось распознать голосовое сообщение. Попробуйте ещё раз.")
        return

    ctx = get_context(user_id)
    try:
        translation = await translate_text(transcription, pair.lang_a, pair.lang_b, ctx)
    except Exception:
        logger.exception("Translation failed after STT")
        await message.answer(f"{transcription}\n\nОшибка перевода.")
        return

    add_to_context(user_id, transcription, translation)
    await message.answer(transcription)
    await message.answer(translation)
    await _send_tts(message, translation)
