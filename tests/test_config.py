import os
import unittest
from unittest.mock import patch

from app.config import Settings


class SettingsTestCase(unittest.TestCase):
    def test_from_env_parses_values(self) -> None:
        env = {
            "TELEGRAM_BOT_TOKEN": "token",
            "ALLOWED_USER_IDS": "1,2,3",
            "STIRLING_BASE_URL": "http://localhost:8080/",
            "STIRLING_API_KEY": "secret-key",
            "MAX_FILE_SIZE_MB": "25",
            "STORAGE_DIR": "/tmp/pdf-bot",
            "LOG_LEVEL": "debug",
            "STIRLING_REQUEST_TIMEOUT_SEC": "45",
            "STIRLING_FIT_OPTION": "fillPage",
            "STIRLING_COLOR_TYPE": "greyscale",
            "MAX_IMAGES_PER_BATCH": "9",
        }

        with patch.dict(os.environ, env, clear=True):
            settings = Settings.from_env()

        self.assertEqual(settings.telegram_bot_token, "token")
        self.assertEqual(settings.allowed_user_ids, {1, 2, 3})
        self.assertEqual(settings.stirling_base_url, "http://localhost:8080")
        self.assertEqual(settings.stirling_api_key, "secret-key")
        self.assertEqual(settings.max_file_size_bytes, 25 * 1024 * 1024)
        self.assertEqual(settings.log_level, "DEBUG")
        self.assertEqual(settings.stirling_request_timeout_sec, 45.0)
        self.assertEqual(settings.stirling_fit_option, "fillPage")
        self.assertEqual(settings.stirling_color_type, "greyscale")
        self.assertEqual(settings.max_images_per_batch, 9)

    def test_from_env_requires_whitelist(self) -> None:
        env = {
            "TELEGRAM_BOT_TOKEN": "token",
            "ALLOWED_USER_IDS": "",
            "STIRLING_BASE_URL": "http://localhost:8080",
            "STIRLING_API_KEY": "secret-key",
        }

        with patch.dict(os.environ, env, clear=True):
            with self.assertRaises(RuntimeError):
                Settings.from_env()
