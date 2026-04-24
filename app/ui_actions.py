from __future__ import annotations

BUTTON_CONVERT = "Convert"
BUTTON_CLEAR = "Clear"


def normalize_action(text: str) -> str | None:
    normalized = text.strip().casefold()
    mapping = {
        BUTTON_CONVERT.casefold(): "done",
        BUTTON_CLEAR.casefold(): "cancel",
        "/convert": "done",
        "/clear": "cancel",
        "/done": "done",
        "/cancel": "cancel",
        "/help": "help",
        "/start": "start",
    }
    return mapping.get(normalized)
