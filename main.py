import asyncio
import logging

from aiogram import Dispatcher

import services.access_store as access_store
from bot import bot
from config import ADMIN_IDS
from handlers.admin import router as admin_router
from handlers.lang import router as lang_router
from handlers.messages import router as messages_router
from handlers.start import router as start_router
from middlewares.access import AccessMiddleware

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


async def main() -> None:
    access_store.init(ADMIN_IDS)

    dp = Dispatcher()

    # Block unauthorized users before any message handler runs
    dp.message.outer_middleware(AccessMiddleware())

    # admin router first — handles callback_query (Approve/Deny buttons)
    dp.include_router(admin_router)
    dp.include_router(start_router)
    dp.include_router(lang_router)
    dp.include_router(messages_router)

    logger.info("Starting AI Translator bot...")
    try:
        await dp.start_polling(bot, allowed_updates=["message", "callback_query"])
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
