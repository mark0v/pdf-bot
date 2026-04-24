import unittest
from pathlib import Path

from app.file_utils import deduplicate_path, file_too_large_text, is_supported_document, safe_filename
from app.ui_actions import normalize_action


class HandlerHelpersTestCase(unittest.TestCase):
    def test_safe_filename_normalizes_text(self) -> None:
        self.assertEqual(safe_filename("hello world!!.png"), "hello_world_.png")
        self.assertEqual(safe_filename("..."), "image")

    def test_is_supported_document_accepts_known_image(self) -> None:
        self.assertTrue(is_supported_document("scan.png", "image/png"))
        self.assertTrue(is_supported_document("scan.jpg", "application/octet-stream"))

    def test_is_supported_document_rejects_unknown_extension(self) -> None:
        self.assertFalse(is_supported_document("scan.pdf", "application/pdf"))

    def test_file_too_large_text_uses_megabytes(self) -> None:
        self.assertEqual(file_too_large_text(20 * 1024 * 1024), "File is too large. Limit: 20 MB.")

    def test_deduplicate_path_adds_numeric_suffix(self) -> None:
        temp_dir = Path("tests_tmp")
        temp_dir.mkdir(exist_ok=True)
        try:
            original = temp_dir / "image.png"
            duplicate = temp_dir / "image_1.png"
            original.write_bytes(b"1")
            duplicate.write_bytes(b"2")
            candidate = deduplicate_path(original)
            self.assertEqual(candidate.name, "image_2.png")
        finally:
            for path in temp_dir.glob("*"):
                path.unlink(missing_ok=True)
            temp_dir.rmdir()

    def test_normalize_action_supports_buttons_and_commands(self) -> None:
        self.assertEqual(normalize_action("Done"), "done")
        self.assertEqual(normalize_action("Add more"), "add")
        self.assertEqual(normalize_action("New batch"), "new")
        self.assertEqual(normalize_action("/cancel"), "cancel")
        self.assertIsNone(normalize_action("hello"))
