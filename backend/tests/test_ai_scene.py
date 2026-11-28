from io import BytesIO

import pytest
from fastapi import HTTPException
from PIL import Image

from app.modules.ai_scene.image import clean_image
from app.modules.ai_scene.router import mock_vision


def test_image_is_normalized_and_metadata_removed():
    original = Image.new("RGB", (10, 20), "green")
    metadata = original.getexif()
    metadata[270] = "Private test metadata"
    data = BytesIO()
    original.save(data, format="JPEG", exif=metadata)
    output, width, height = clean_image(data.getvalue(), "image/jpeg")
    with Image.open(BytesIO(output)) as cleaned:
        assert not cleaned.getexif()
    assert len(mock_vision(width, height).objects) == 3


def test_invalid_image_is_rejected():
    with pytest.raises(HTTPException, match="422"):
        clean_image(b"untrusted data", "image/png")
