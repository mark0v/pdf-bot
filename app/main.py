from __future__ import annotations

import logging

from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
)

from app.config import Settings
from app.handlers import (
    action_button,
    cancel_command,
    done_command,
    fallback_text,
    help_command,
    image_message,
    new_command,
    start_command,
    status_command,
)
from app.sessions import SessionStore
from app.stirling import StirlingClient


def build_application(settings: Settings) -> Application:
    application = Application.builder().token(settings.telegram_bot_token).build()
    application.bot_data["settings"] = settings
    application.bot_data["session_store"] = SessionStore(settings.storage_dir)
    application.bot_data["stirling_client"] = StirlingClient(settings)

    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("new", new_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("cancel", cancel_command))
    application.add_handler(CommandHandler("done", done_command))
    application.add_handler(MessageHandler(filters.PHOTO | filters.Document.IMAGE, image_message))
    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            action_button,
        )
    )
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, fallback_text))
    return application


def configure_logging(log_level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, log_level, logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )


def main() -> None:
    settings = Settings.from_env()
    configure_logging(settings.log_level)
    application = build_application(settings)
    application.run_polling(allowed_updates=["message"])


if __name__ == "__main__":
    main()
