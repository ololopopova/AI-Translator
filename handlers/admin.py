from aiogram import Bot, Router
from aiogram.filters import Command
from aiogram.filters.callback_data import CallbackData
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from services.access_store import allow_user, get_allowed_users, is_admin, is_allowed, revoke_user

router = Router()


# ── Callback data schemas ─────────────────────────────────────────────────────

class ApprovalCB(CallbackData, prefix="appr"):
    action: str   # "approve" | "deny"
    user_id: int


class RevokeCB(CallbackData, prefix="revoke"):
    user_id: int


# ── Keyboards ─────────────────────────────────────────────────────────────────

def approval_keyboard(user_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(
            text="✅ Разрешить",
            callback_data=ApprovalCB(action="approve", user_id=user_id).pack(),
        ),
        InlineKeyboardButton(
            text="❌ Отклонить",
            callback_data=ApprovalCB(action="deny", user_id=user_id).pack(),
        ),
    ]])


def users_keyboard(user_ids: list[int]) -> InlineKeyboardMarkup:
    """One button per user — tap to revoke."""
    rows = [
        [InlineKeyboardButton(
            text=f"🗑 {uid}",
            callback_data=RevokeCB(user_id=uid).pack(),
        )]
        for uid in user_ids
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


# ── Handlers ──────────────────────────────────────────────────────────────────

@router.callback_query(ApprovalCB.filter())
async def handle_approval(query: CallbackQuery, callback_data: ApprovalCB, bot: Bot) -> None:
    if not is_admin(query.from_user.id):
        await query.answer("Нет доступа.", show_alert=True)
        return

    user_id = callback_data.user_id

    if callback_data.action == "approve":
        allow_user(user_id)
        await query.message.edit_text(query.message.text + "\n\n✅ Доступ выдан.")
        await bot.send_message(
            user_id,
            "Вам выдан доступ к боту-переводчику! Отправьте /start чтобы начать."
        )
        await query.answer("Доступ выдан.")
    else:
        await query.message.edit_text(query.message.text + "\n\n❌ Отклонено.")
        await query.answer("Отклонено.")


@router.callback_query(RevokeCB.filter())
async def handle_revoke(query: CallbackQuery, callback_data: RevokeCB) -> None:
    if not is_admin(query.from_user.id):
        await query.answer("Нет доступа.", show_alert=True)
        return

    user_id = callback_data.user_id
    revoke_user(user_id)

    # Refresh the list in the same message
    users = sorted(get_allowed_users())
    if users:
        await query.message.edit_text(
            _users_text(users),
            reply_markup=users_keyboard(users),
        )
    else:
        await query.message.edit_text("Список пользователей пуст.")
    await query.answer(f"{user_id} — доступ отозван.")


@router.message(Command("users"))
async def cmd_users(message: Message) -> None:
    if not is_admin(message.from_user.id):
        return

    users = sorted(get_allowed_users())
    if not users:
        await message.answer("Нет пользователей с доступом.")
        return

    await message.answer(
        _users_text(users),
        reply_markup=users_keyboard(users),
    )


@router.message(Command("grant"))
async def cmd_grant(message: Message, bot: Bot) -> None:
    if not is_admin(message.from_user.id):
        return

    parts = (message.text or "").split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("Использование: /grant <user_id>")
        return

    user_id = int(parts[1])

    if is_allowed(user_id):
        await message.answer(f"{user_id} уже имеет доступ.")
        return

    allow_user(user_id)
    await message.answer(f"✅ Доступ выдан: {user_id}")

    try:
        await bot.send_message(
            user_id,
            "Вам выдан доступ к боту-переводчику! Отправьте /start чтобы начать."
        )
    except Exception:
        await message.answer("(не удалось уведомить пользователя — возможно, бот ещё не запущен с его стороны)")


# ── Helpers ───────────────────────────────────────────────────────────────────

def _users_text(user_ids: list[int]) -> str:
    lines = "\n".join(f"• {uid}" for uid in user_ids)
    return f"Пользователи с доступом ({len(user_ids)}):\n\n{lines}\n\nНажмите на ID чтобы отозвать доступ."
