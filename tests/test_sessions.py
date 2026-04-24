import shutil
import unittest
from pathlib import Path

from app.sessions import SessionStore, StoredImage


class SessionStoreTestCase(unittest.IsolatedAsyncioTestCase):
    async def test_add_and_clear_images(self) -> None:
        temp_dir = Path("tests_tmp_sessions")
        shutil.rmtree(temp_dir, ignore_errors=True)
        temp_dir.mkdir(parents=True, exist_ok=True)
        try:
            store = SessionStore(temp_dir)
            session = await store.get_or_create(42)
            image_path = session.workspace / "one.png"
            image_path.write_bytes(b"123")

            await store.add_image(
                42,
                StoredImage(
                    original_name="one.png",
                    path=image_path,
                    size_bytes=3,
                ),
            )

            loaded = await store.get(42)
            self.assertIsNotNone(loaded)
            self.assertEqual(len(loaded.images), 1)

            await store.clear(42)
            self.assertIsNone(await store.get(42))
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)
