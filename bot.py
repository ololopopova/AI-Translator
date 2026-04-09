from aiogram import Bot
from aiogram.client.default import DefaultBotProperties

from config import BOT_TOKEN

# parse_mode=None — translation output is user-controlled and may contain HTML chars
bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=None))
