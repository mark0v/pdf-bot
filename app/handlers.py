from __future__ import annotations

import logging
import re
from pathlib import Path

from telegram import File, InputFile, Update
from telegram.ext import ContextTypes

from app.config import Settings
from app.sessions import SessionStore, StoredImage
from app.stirling import StirlingClient, StirlingError

LOGGER = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif"}
SUPPORTED_MIME_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "image/bmp",
    "image/gif",
}


def get_settings(context: ContextTypes.DEFAULT_TYPE) -> Settings:
    return context.application.bot_data["settings"]


def get_session_store(context: ContextTypes.DEFAULT_TYPE) -> SessionStore:
    return context.application.bot_data["session_store"]


def get_stirling_client(context: ContextTypes.DEFAULT_TYPE) -> StirlingClient:
    return context.application.bot_data["stirling_client"]


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await ensure_allowed(update, context):
        return

    await update.effective_message.reply_text(
        "Private PDF bot is ready.\n"
        "Send one or more images, then use /done to receive a PDF.\n"
        "Use /new to reset the current batch and /cancel to delete it."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await ensure_allowed(update, context):
        return

    await update.effective_message.reply_text(
        "Workflow:\n"
        "1. Send images as photos or files.\n"
        "2. Repeat until the batch is complete.\n"
        "3. Send /done to build one PDF.\n\n"
        "Commands:\n"
        "/new - reset current batch\n"
        "/status - show current batch size\n"
        "/cancel - delete current batch"
    )


async def new_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await ensure_allowed(update, context):
        return

    session_store = get_session_store(context)
    await session_store.reset(update.effective_user.id)
    await update.effective_message.reply_text("Batch reset. Send images and finish with /done.")


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await ensure_allowed(update, context):
        return

    session_store = get_session_store(context)
    session = await session_store.get(update.effective_user.id)
    image_count = len(session.images) if session else 0
    await update.effective_message.reply_text(f"Current batch contains {image_count} image(s).")


async def cancel_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await ensure_allowed(update, context):
        return

    session_store = get_session_store(context)
    await session_store.clear(update.effective_user.id)
    await update.effective_message.reply_text("Batch deleted.")


async def image_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await ensure_allowed(update, context):
        return

    message = update.effective_message
    settings = get_settings(context)
    session_store = get_session_store(context)

    if message.photo:
        largest_photo = message.photo[-1]
        file_size = largest_photo.file_size or 0
        if file_size > settings.max_file_size_bytes:
            await message.reply_text(_file_too_large_text(settings.max_file_size_bytes))
            return

        file = await context.bot.get_file(largest_photo.file_id)
        filename = f"photo_{largest_photo.file_unique_id}.jpg"
    elif message.document:
        document = message.document
        file_size = document.file_size or 0
        if file_size > settings.max_file_size_bytes:
            await message.reply_text(_file_too_large_text(settings.max_file_size_bytes))
            return

        if not _is_supported_document(document.file_name or "", document.mime_type or ""):
            await message.reply_text("Unsupported file type. Send JPG, PNG, WEBP, BMP or GIF.")
            return

        file = await context.bot.get_file(document.file_id)
        filename = document.file_name or f"image_{document.file_unique_id}"
    else:
        return

    session = await session_store.get_or_create(update.effective_user.id)
    if len(session.images) >= settings.max_images_per_batch:
        await message.reply_text(
            f"Batch limit reached. Maximum: {settings.max_images_per_batch} image(s). "
            "Use /done or /new."
        )
        return

    target_path = session.workspace / _safe_filename(filename)
    target_path = _deduplicate_path(target_path)
    await _download_to_path(file, target_path)
    stored_image = StoredImage(
        original_name=filename,
        path=target_path,
        size_bytes=target_path.stat().st_size,
    )
    session = await session_store.add_image(update.effective_user.id, stored_image)
    await message.reply_text(f"Image accepted. Current batch size: {len(session.images)}.")


async def done_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await ensure_allowed(update, context):
        return

    user_id = update.effective_user.id
    message = update.effective_message
    session_store = get_session_store(context)
    session = await session_store.get(user_id)

    if session is None or not session.images:
        await message.reply_text("The current batch is empty. Send images first.")
        return

    stirling_client = get_stirling_client(context)
    output_path = session.workspace / "result.pdf"
    await message.reply_text("Converting images to PDF...")

    try:
        pdf_path = await stirling_client.images_to_pdf(
            [stored_image.path for stored_image in session.images],
            output_path,
        )
    except StirlingError as exc:
        LOGGER.exception("Stirling conversion failed for user_id=%s", user_id)
        await message.reply_text(f"Conversion failed: {exc}")
        return
    except Exception:
        LOGGER.exception("Unexpected conversion failure for user_id=%s", user_id)
        await message.reply_text("Conversion failed due to an unexpected internal error.")
        return

    filename = f"images_{user_id}.pdf"
    with pdf_path.open("rb") as pdf_stream:
        await message.reply_document(
            document=InputFile(pdf_stream, filename=filename),
            caption="Done.",
        )

    await session_store.clear(user_id)


async def fallback_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await ensure_allowed(update, context):
        return

    await update.effective_message.reply_text(
        "Send images as photos or image documents, then use /done."
    )


async def ensure_allowed(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user = update.effective_user
    if user is None:
        return False

    settings = get_settings(context)
    if user.id in settings.allowed_user_ids:
        return True

    LOGGER.warning(
        "Access denied for user_id=%s username=%s",
        user.id,
        user.username,
    )
    if update.effective_message:
        await update.effective_message.reply_text("Access denied.")
    return False


async def _download_to_path(file: File, target_path: Path) -> None:
    target_path.parent.mkdir(parents=True, exist_ok=True)
    await file.download_to_drive(custom_path=str(target_path))


def _safe_filename(filename: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", filename).strip("._")
    return cleaned or "image"


def _deduplicate_path(path: Path) -> Path:
    if not path.exists():
        return path

    stem = path.stem
    suffix = path.suffix
    index = 1
    while True:
        candidate = path.with_name(f"{stem}_{index}{suffix}")
        if not candidate.exists():
            return candidate
        index += 1


def _is_supported_document(filename: str, mime_type: str) -> bool:
    extension = Path(filename).suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        return False
    if not mime_type:
        return True
    return mime_type in SUPPORTED_MIME_TYPES or mime_type.startswith("image/")


def _file_too_large_text(max_file_size_bytes: int) -> str:
    max_mb = max_file_size_bytes // (1024 * 1024)
    return f"File is too large. Limit: {max_mb} MB."
