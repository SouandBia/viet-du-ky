from io import BytesIO

from fastapi import Request
from PIL import Image, ImageOps, UnidentifiedImageError

from app.core.errors import reject

MAX_BYTES = 2 * 1024 * 1024
FORMATS = {"image/png": "PNG", "image/jpeg": "JPEG"}


async def read_upload(request: Request) -> tuple[bytes, str]:
    mime = request.headers.get("content-type", "")
    if mime not in FORMATS:
        raise reject("unsupported_image", 415)
    data = bytearray()
    async for chunk in request.stream():
        if len(chunk) + len(data) > MAX_BYTES:
            raise reject("upload_too_large", 413)
        data.extend(chunk)
    return bytes(data), mime


def clean_image(raw: bytes, mime: str):
    try:
        with Image.open(BytesIO(raw), formats=[FORMATS[mime]]) as image:
            if (
                image.width * image.height > 1_500_000
                or image.width > 2048
                or image.height > 2048
            ):
                raise reject("image_dimensions", 422)
            if getattr(image, "n_frames", 1) != 1:
                raise reject("animated_image", 422)
            image.load()
            rgb = ImageOps.exif_transpose(image).convert("RGB")
            rgb.thumbnail((800, 800))
            rgb.info.clear()
            output = BytesIO()
            rgb.save(output, format="PNG")
            cleaned = output.getvalue()
            if len(cleaned) > MAX_BYTES:
                raise reject("image_dimensions", 422)
            return cleaned, rgb.width, rgb.height
    except (OSError, ValueError, UnidentifiedImageError, Image.DecompressionBombError):
        raise reject("invalid_image", 422) from None
