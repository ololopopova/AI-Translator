from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import Message

from config import ADMIN_USERNAME
from services.access_store import is_allowed


class AccessMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message, dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: dict[str, Any],
    ) -> Any:
        user_id = event.from_user.id

        if is_allowed(user_id):
            return await handler(event, data)

        # Always let /start through — start handler sends the approval request to admin
        if event.text and event.text.startswith("/start"):
            return await handler(event, data)

        await event.answer(
            f"Ваш ID: {user_id}\n\n"
            f"Напишите {ADMIN_USERNAME} для получения доступа к супер переводчику."
        )
