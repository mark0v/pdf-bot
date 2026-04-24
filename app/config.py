from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _require_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def _parse_allowed_user_ids(raw_value: str) -> set[int]:
    user_ids: set[int] = set()
    for item in raw_value.split(","):
        stripped = item.strip()
        if not stripped:
            continue
        try:
            user_ids.add(int(stripped))
        except ValueError as exc:
            raise RuntimeError(f"Invalid user id in ALLOWED_USER_IDS: {stripped}") from exc
    if not user_ids:
        raise RuntimeError("ALLOWED_USER_IDS must contain at least one numeric Telegram user id")
    return user_ids


@dataclass(frozen=True)
class Settings:
    telegram_bot_token: str
    allowed_user_ids: set[int]
    stirling_base_url: str
    stirling_api_key: str
    max_file_size_bytes: int
    storage_dir: Path
    log_level: str
    stirling_request_timeout_sec: float
    stirling_fit_option: str
    stirling_color_type: str
    max_images_per_batch: int

    @classmethod
    def from_env(cls) -> "Settings":
        max_file_size_mb = int(os.getenv("MAX_FILE_SIZE_MB", "20"))
        storage_dir = Path(os.getenv("STORAGE_DIR", "/data")).resolve()
        return cls(
            telegram_bot_token=_require_env("TELEGRAM_BOT_TOKEN"),
            allowed_user_ids=_parse_allowed_user_ids(_require_env("ALLOWED_USER_IDS")),
            stirling_base_url=_require_env("STIRLING_BASE_URL").rstrip("/"),
            stirling_api_key=_require_env("STIRLING_API_KEY"),
            max_file_size_bytes=max_file_size_mb * 1024 * 1024,
            storage_dir=storage_dir,
            log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
            stirling_request_timeout_sec=float(os.getenv("STIRLING_REQUEST_TIMEOUT_SEC", "120")),
            stirling_fit_option=os.getenv("STIRLING_FIT_OPTION", "maintainAspectRatio"),
            stirling_color_type=os.getenv("STIRLING_COLOR_TYPE", "color"),
            max_images_per_batch=int(os.getenv("MAX_IMAGES_PER_BATCH", "20")),
        )
