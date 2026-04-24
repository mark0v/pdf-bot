from __future__ import annotations

BUTTON_CONVERT = "Convert"
BUTTON_NEW_BATCH = "New batch"
BUTTON_CLEAR = "Clear"


def normalize_action(text: str) -> str | None:
    normalized = text.strip().casefold()
    mapping = {
        BUTTON_CONVERT.casefold(): "done",
        BUTTON_NEW_BATCH.casefold(): "new",
        BUTTON_CLEAR.casefold(): "cancel",
        "/done": "done",
        "/new": "new",
        "/cancel": "cancel",
        "/status": "status",
        "/help": "help",
        "/start": "start",
    }
    return mapping.get(normalized)
