from __future__ import annotations

from pathlib import Path
from typing import Iterable

import httpx

from app.config import Settings


class StirlingError(Exception):
    pass


class StirlingClient:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._timeout = httpx.Timeout(settings.stirling_request_timeout_sec)

    async def images_to_pdf(self, image_paths: Iterable[Path], output_path: Path) -> Path:
        files_to_upload = []
        opened_files = []
        try:
            for image_path in image_paths:
                file_handle = image_path.open("rb")
                opened_files.append(file_handle)
                files_to_upload.append(
                    (
                        "fileInput",
                        (image_path.name, file_handle, _guess_content_type(image_path)),
                    )
                )

            if not files_to_upload:
                raise StirlingError("No images were provided for conversion")

            data = {
                "fitOption": self._settings.stirling_fit_option,
                "colorType": self._settings.stirling_color_type,
            }
            headers = {
                "X-API-KEY": self._settings.stirling_api_key,
            }
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                response = await client.post(
                    f"{self._settings.stirling_base_url}/api/v1/convert/img/pdf",
                    data=data,
                    headers=headers,
                    files=files_to_upload,
                )

            if response.status_code >= 400:
                raise StirlingError(
                    f"Stirling-PDF returned {response.status_code}: {response.text[:500]}"
                )

            content_type = response.headers.get("content-type", "")
            if "application/pdf" not in content_type.lower():
                raise StirlingError(
                    f"Unexpected response content type from Stirling-PDF: {content_type or 'unknown'}"
                )

            output_path.write_bytes(response.content)
            return output_path
        except httpx.HTTPError as exc:
            raise StirlingError("Could not reach Stirling-PDF") from exc
        finally:
            for file_handle in opened_files:
                file_handle.close()


def _guess_content_type(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".png":
        return "image/png"
    if suffix in {".jpg", ".jpeg"}:
        return "image/jpeg"
    if suffix == ".webp":
        return "image/webp"
    if suffix == ".bmp":
        return "image/bmp"
    if suffix == ".gif":
        return "image/gif"
    return "application/octet-stream"
