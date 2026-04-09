import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN: str = os.environ["TELEGRAM_BOT_TOKEN"]
OPENAI_API_KEY: str = os.environ["OPENAI_API_KEY"]
ADMIN_IDS: str = os.environ["ADMIN_IDS"]          # comma-separated, e.g. "123456789"
ADMIN_USERNAME: str = os.environ.get("ADMIN_USERNAME", "@admin")  # shown to blocked users
