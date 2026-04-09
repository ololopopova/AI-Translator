# AI Translator Bot

A Telegram bot that translates text and voice messages between two configurable languages. Replies with both translated text and a voice message.

## Features

- Bidirectional translation — detects the language automatically and translates to the other
- Voice input (STT) and voice output (TTS)
- Conversation context — the model remembers recent exchanges for consistent translation
- Per-user language pair settings
- Access control — admin approves new users via inline buttons

## Models

| Task | Model |
|------|-------|
| Translation | `gpt-4.1-mini` |
| Speech-to-text | `gpt-4o-mini-transcribe` |
| Text-to-speech | `gpt-4o-mini-tts` |

## Commands

| Command | Description |
|---------|-------------|
| `/start` | Welcome message |
| `/ru_en` | Switch to Russian ↔ English |
| `/ru_gr` | Switch to Russian ↔ Greek |
| `/lang <lang1>-<lang2>` | Set any language pair, e.g. `/lang español-français` |
| `/reset` | Clear conversation context |
| `/users` | *(admin)* List users with access — tap an ID to revoke |
| `/grant <id>` | *(admin)* Grant access by Telegram user ID |

## Setup

### 1. Clone and configure

```bash
cp .env.example .env
```

Fill in `.env`:

```
TELEGRAM_BOT_TOKEN=your_token
OPENAI_API_KEY=sk-...
ADMIN_IDS=123456789          # your Telegram ID, comma-separated for multiple admins
ADMIN_USERNAME=@YourUsername # shown to users without access
```

### 2. Run with Docker

```bash
touch allowed_users.json     # persist approved users across rebuilds
docker compose up -d
```

### 3. Run locally

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Access Control

When a new user sends `/start`, all admins receive a notification with **Approve / Deny** buttons. Approved users are stored in `allowed_users.json` and persist across restarts.

## Project Structure

```
├── main.py                  # Entry point
├── bot.py                   # Bot instance
├── config.py                # Environment variables
├── handlers/
│   ├── start.py             # /start
│   ├── lang.py              # /lang, /ru_en, /ru_gr
│   ├── messages.py          # Text and voice handlers
│   └── admin.py             # /users, /grant, approval callbacks
├── services/
│   ├── ai_client.py         # OpenAI API calls
│   ├── language_store.py    # Per-user language pair + context
│   └── access_store.py      # User access management
└── middlewares/
    └── access.py            # Blocks unauthorized users
```
