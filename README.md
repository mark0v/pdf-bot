# PDF Bot MVP

Telegram bot for private `images -> PDF` conversion through Stirling-PDF.

## Features

- accepts images from Telegram as photos or image documents
- stores files in a per-user temporary workspace
- converts one or more images into a single PDF through Stirling-PDF
- returns the generated PDF to Telegram
- blocks access for users outside `ALLOWED_USER_IDS`
- validates file size and image type
- limits the number of images in one batch
- runs in Docker Compose

## Commands

- `/start` - intro and quick help
- `/help` - usage guide
- `/new` - reset current image batch
- `/done` - generate PDF from uploaded images
- `/cancel` - delete current batch
- `/status` - show current batch size

## Local run

1. Copy `.env.example` to `.env`
2. Fill `TELEGRAM_BOT_TOKEN` and `ALLOWED_USER_IDS`
3. Start:

```bash
docker compose up -d --build
```

## Tests

```bash
python -m unittest discover -s tests
```

## VM deploy

The bot expects a reachable Stirling-PDF instance at:

```text
http://192.168.50.135:8080
```

Suggested deployment directory on VM:

```text
~/pdf-bot
```

### Deploy steps

```bash
mkdir -p ~/pdf-bot
cd ~/pdf-bot
# copy project files here
cp .env.example .env
# edit .env with real values
docker compose up -d --build
docker compose logs -f pdf-bot
```

### Deploy from local machine

If your local SSH config already contains alias `PDF`, you can deploy from this repository with:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\deploy-vm.ps1
```

## Notes

- The bot uses long polling, so no inbound webhook is required.
- `MAX_FILE_SIZE_MB` should stay conservative to avoid Telegram and memory issues.
- `MAX_IMAGES_PER_BATCH` prevents oversized batches from overwhelming the bot.
- The bot will refuse unsupported files before calling Stirling-PDF.
- If Stirling-PDF login is enabled, set `STIRLING_API_KEY` in `.env` and the bot will send it as `X-API-KEY`.
