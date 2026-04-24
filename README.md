# PDF Telegram Bot for Stirling-PDF

Private Telegram bot for converting images into a single PDF through [Stirling-PDF](https://github.com/Stirling-Tools/Stirling-PDF), an open-source PDF toolkit.

The project is intentionally small and focused:
- receive one or more images in Telegram
- send them to Stirling-PDF
- return the generated PDF back to the user
- allow access only to approved Telegram user IDs

The current MVP is optimized for one operation:
- `images -> PDF`

## Why this project exists

This bot is a thin Telegram interface over the open-source Stirling-PDF API.

Instead of exposing Stirling-PDF directly to end users, the bot gives a simpler private workflow:
1. send images in Telegram
2. press `Convert`
3. get the PDF back

That makes it useful for small private teams, internal workflows, or personal automation.

## Stack

- Python 3.12
- [python-telegram-bot](https://github.com/python-telegram-bot/python-telegram-bot)
- `httpx`
- Docker Compose
- Stirling-PDF API

## Current functionality

- accepts Telegram photos
- accepts image files sent as Telegram documents
- supports common image formats:
  - JPG
  - JPEG
  - PNG
  - WEBP
  - BMP
  - GIF
- groups multiple uploaded images into one batch
- converts the whole batch into one PDF through Stirling-PDF
- returns the result back to Telegram
- rejects users outside the whitelist
- enforces file size and batch size limits

## User experience

The bot uses a simple persistent Telegram keyboard:

- `Convert`
- `Clear`

Expected flow:
1. send one or more images
2. press `Convert`
3. receive a generated PDF

If the batch should be discarded, press `Clear`.

## Project structure

```text
app/
  config.py         environment-based settings
  file_utils.py     filename and file validation helpers
  handlers.py       Telegram handlers and user flow
  main.py           application bootstrap
  sessions.py       in-memory user session storage
  stirling.py       Stirling-PDF API client
  ui_actions.py     button labels and action normalization

assets/
  bot-icon.png      bot avatar/icon

scripts/
  deploy-vm.ps1     deployment helper for VM with SSH alias

tests/
  test_config.py
  test_handlers.py
  test_sessions.py
```

## Requirements

- Python 3.12+ for local development
- Docker and Docker Compose for containerized run
- a Telegram bot token from BotFather
- a reachable Stirling-PDF instance
- a Stirling-PDF API key if login is enabled

## Configuration

All runtime secrets and environment-specific values must live in `.env`.

Do not put secrets into tracked source files.

Copy the template:

```bash
cp .env.example .env
```

Fill these values in `.env`:

### Required

- `TELEGRAM_BOT_TOKEN`
  - token from BotFather
- `ALLOWED_USER_IDS`
  - comma-separated Telegram user IDs
  - example: `123456789,987654321`
- `STIRLING_BASE_URL`
  - example: `http://192.168.50.135:8080`
- `STIRLING_API_KEY`
  - Stirling-PDF API key used as `X-API-KEY`

### Optional tuning

- `MAX_FILE_SIZE_MB`
  - per-file limit
- `MAX_IMAGES_PER_BATCH`
  - max number of images in one PDF batch
- `STORAGE_DIR`
  - temp workspace inside the container
- `LOG_LEVEL`
  - usually `INFO`
- `STIRLING_REQUEST_TIMEOUT_SEC`
  - API timeout
- `STIRLING_FIT_OPTION`
  - image placement mode passed to Stirling-PDF
- `STIRLING_COLOR_TYPE`
  - color mode passed to Stirling-PDF

## Security notes

This repository is meant to be public-safe.

That means:
- `.env` is ignored by git
- real bot token must never be committed
- real Stirling API key must never be committed
- real private user IDs should not be hardcoded into tracked files

Only placeholders belong in:
- `.env.example`

Real values belong only in:
- local `.env`
- remote `.env` on the VM

## Stirling-PDF setup

This bot was built to work with [Stirling-PDF](https://github.com/Stirling-Tools/Stirling-PDF).

If Stirling-PDF login is enabled, the bot must send:

- `X-API-KEY: <your key>`

The bot already supports that through `STIRLING_API_KEY`.

Example target URL:

```text
http://192.168.50.135:8080
```

## Local development

Install dependencies:

```bash
pip install -r requirements.txt
```

Run locally:

```bash
python -m app.main
```

Or run through Docker Compose:

```bash
docker compose up -d --build
```

Follow logs:

```bash
docker compose logs -f pdf-bot
```

## Tests

Run unit tests:

```bash
python -m unittest discover -s tests
```

Quick syntax check:

```bash
python -m compileall app tests
```

## Deployment to VM

This project includes a PowerShell deployment helper:

- `scripts/deploy-vm.ps1`

It expects:
- an SSH alias named `PDF`
- a writable remote directory
- Docker Compose available on the VM

Default remote directory:

```text
~/pdf-bot
```

Deploy:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\deploy-vm.ps1
```

What the script does:
1. creates the remote directory
2. uploads the application files
3. uploads local `.env`
4. rebuilds the container on the VM
5. starts the bot
6. prints service status and recent logs

## Bot icon

A simple bot avatar is included here:

- `assets/bot-icon.png`

It was designed to stay readable at small Telegram sizes:
- strong contrast
- minimal details
- document + image motif

## Operational notes

- The bot uses long polling, not webhooks.
- Only one running instance should poll Telegram for the same token.
- If you see Telegram `409 Conflict`, another bot process is polling with the same token.
- Temporary user files are stored in the configured storage directory and cleared when the batch is cleared or finished.

## Limitations

Current MVP scope:
- only `images -> PDF`

Not implemented yet:
- merge PDFs
- split PDFs
- compress PDFs
- OCR
- other Stirling-PDF operations

## Future extensions

Natural next steps:
- add more Stirling-PDF operations
- add better structured logging
- add archive/zip handling where needed
- add per-user rate limiting
- add persistent state if longer workflows become necessary
