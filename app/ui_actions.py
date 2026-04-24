from __future__ import annotations

BUTTON_ADD_MORE = "Add more"
BUTTON_DONE = "Done"
BUTTON_NEW_BATCH = "New batch"
BUTTON_CANCEL = "Cancel"
BUTTON_STATUS = "Status"


def normalize_action(text: str) -> str | None:
    normalized = text.strip().casefold()
    mapping = {
        BUTTON_DONE.casefold(): "done",
        BUTTON_ADD_MORE.casefold(): "add",
        BUTTON_NEW_BATCH.casefold(): "new",
        BUTTON_CANCEL.casefold(): "cancel",
        BUTTON_STATUS.casefold(): "status",
        "/done": "done",
        "/new": "new",
        "/cancel": "cancel",
        "/status": "status",
        "/help": "help",
        "/start": "start",
    }
    return mapping.get(normalized)
