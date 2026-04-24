from __future__ import annotations

import asyncio
import shutil
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class StoredImage:
    original_name: str
    path: Path
    size_bytes: int


@dataclass
class UserSession:
    workspace: Path
    images: list[StoredImage] = field(default_factory=list)


class SessionStore:
    def __init__(self, base_dir: Path) -> None:
        self._base_dir = base_dir
        self._base_dir.mkdir(parents=True, exist_ok=True)
        self._sessions: dict[int, UserSession] = {}
        self._lock = asyncio.Lock()

    async def reset(self, user_id: int) -> UserSession:
        async with self._lock:
            existing = self._sessions.pop(user_id, None)
            if existing is not None:
                shutil.rmtree(existing.workspace, ignore_errors=True)
            workspace = self._base_dir / str(user_id)
            workspace.mkdir(parents=True, exist_ok=True)
            session = UserSession(workspace=workspace)
            self._sessions[user_id] = session
            return session

    async def get_or_create(self, user_id: int) -> UserSession:
        async with self._lock:
            session = self._sessions.get(user_id)
            if session is not None:
                return session
            workspace = self._base_dir / str(user_id)
            workspace.mkdir(parents=True, exist_ok=True)
            session = UserSession(workspace=workspace)
            self._sessions[user_id] = session
            return session

    async def get(self, user_id: int) -> UserSession | None:
        async with self._lock:
            return self._sessions.get(user_id)

    async def add_image(self, user_id: int, stored_image: StoredImage) -> UserSession:
        async with self._lock:
            session = self._sessions.get(user_id)
            if session is None:
                workspace = self._base_dir / str(user_id)
                workspace.mkdir(parents=True, exist_ok=True)
                session = UserSession(workspace=workspace)
                self._sessions[user_id] = session
            session.images.append(stored_image)
            return session

    async def clear(self, user_id: int) -> None:
        async with self._lock:
            session = self._sessions.pop(user_id, None)
            if session is not None:
                shutil.rmtree(session.workspace, ignore_errors=True)

