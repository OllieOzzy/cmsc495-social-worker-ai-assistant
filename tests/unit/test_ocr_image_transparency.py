"""Preserve visible ink when normalizing transparent images for recognition."""

from io import BytesIO

import pytest
from PIL import Image

from documentation_assistant.backend.ocr import worker


@pytest.mark.parametrize("mode", ["RGBA", "LA", "P", "RGB"])
def test_image_normalization_preserves_ink_and_white_background(monkeypatch, mode):
    """Check actual decoded PNG pixels, including palette and grayscale transparency."""
    if mode == "P":
        image = Image.new("P", (4, 4), 0)
        # Both entries have black RGB values; alpha distinguishes paper from ink.
        image.putpalette([0] * 768)
        image.info["transparency"] = 0
        image.putpixel((1, 1), 1)
    elif mode == "LA":
        image = Image.new("LA", (4, 4), (0, 0))
        image.putpixel((1, 1), (0, 255))
    elif mode == "RGBA":
        image = Image.new("RGBA", (4, 4), (0, 0, 0, 0))
        image.putpixel((1, 1), (0, 0, 0, 255))
        image.putpixel((2, 2), (0, 0, 0, 128))
    else:
        image = Image.new("RGB", (4, 4), "white")
        image.putpixel((1, 1), (0, 0, 0))
    data = BytesIO()
    image.save(data, format="PNG")

    def recognize(normalized):
        """Check the pixels passed to the mocked recognition boundary."""
        assert normalized.mode == "RGB"
        assert normalized.getpixel((0, 0)) == (255, 255, 255)
        assert normalized.getpixel((1, 1)) == (0, 0, 0)
        if mode == "RGBA":
            assert normalized.getpixel((2, 2)) == (127, 127, 127)
        return "Visible notes"

    monkeypatch.setattr(worker, "_recognize", recognize)
    assert worker.extract_pages(data.getvalue()).text == "Visible notes"
