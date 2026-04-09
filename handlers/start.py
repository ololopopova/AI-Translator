from aiogram import Bot, Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from config import ADMIN_USERNAME
from handlers.admin import approval_keyboard
from services.access_store import get_admins, is_admin, is_allowed

router = Router()

_WELCOME = (
    "Привет! Я бот-переводчик с голосом.\n\n"
    "Быстрые пары:\n"
    "/ru_en — Russian ↔ English\n"
    "/ru_gr — Russian ↔ Greek\n\n"
    "Команды:\n"
    "/lang <язык1>-<язык2> — установить любую пару\n"
    "/reset — сбросить контекст разговора\n\n"
    "По умолчанию: Russian ↔ English\n\n"
    "Отправьте текст или голосовое сообщение — я переведу и отвечу текстом и голосом."
)

_WELCOME_ADMIN = _WELCOME + (
    "\n\nАдмин-команды:\n"
    "/users — список пользователей (нажмите ID чтобы отозвать)\n"
    "/grant <id> — выдать доступ по ID"
)


@router.message(CommandStart())
async def cmd_start(message: Message, bot: Bot) -> None:
    user = message.from_user

    if not is_allowed(user.id):
        # Notify all admins with Approve/Deny buttons
        username_part = f" (@{user.username})" if user.username else ""
        notification = (
            f"Новый пользователь запрашивает доступ:\n"
            f"{user.full_name}{username_part}\n"
            f"ID: {user.id}"
        )
        for admin_id in get_admins():
            await bot.send_message(admin_id, notification, reply_markup=approval_keyboard(user.id))

        await message.answer(
            f"Ваш ID: {user.id}\n\n"
            f"Запрос отправлен администратору.\n"
            f"Также можете написать {ADMIN_USERNAME}."
        )
        return

    await message.answer(_WELCOME_ADMIN if is_admin(user.id) else _WELCOME)
