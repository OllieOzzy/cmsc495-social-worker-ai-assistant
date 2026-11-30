"""Decode bounded documents and recognize text using installed local models.

The parent starts a fresh process for each document and enforces its timeout.
Stdout carries only UTF-8 result JSON; diagnostics never go to the API response.
"""

import sys
import warnings
from contextlib import closing, redirect_stdout
from functools import lru_cache
from io import BytesIO
from math import isfinite
from pathlib import Path

from documentation_assistant.backend.ocr.service import validate_upload
from documentation_assistant.backend.schemas.documents import (
    MAX_DOCUMENT_PAGES,
    MAX_IMAGE_PIXELS,
    MAX_UPLOAD_BYTES,
    ExtractedDocument,
)


@lru_cache(maxsize=1)
def _engine():
    """Load bundled models once per worker, with no implicit model downloads."""
    import rapidocr
    from rapidocr import RapidOCR

    root = Path(rapidocr.__file__).parent / "models"
    models = {
        "Det.model_path": root / "PP-OCRv6_det_small.onnx",
        "Cls.model_path": root / "ch_ppocr_mobile_v2.0_cls_mobile.onnx",
        "Rec.model_path": root / "PP-OCRv6_rec_small.onnx",
    }
    if any(not path.is_file() for path in models.values()):
        raise ImportError("Missing installed OCR models.")
    return RapidOCR(
        params={
            **{key: str(path) for key, path in models.items()},
            "Global.log_level": "error",
            "EngineConfig.onnxruntime.intra_op_num_threads": 2,
            "EngineConfig.onnxruntime.inter_op_num_threads": 1,
        }
    )


def _check_dimensions(width: float, height: float) -> None:
    """Bound decoded dimensions before allocating raster buffers."""
    if (
        not isfinite(width * height)
        or min(width, height) <= 0
        or max(width, height) > 10_000
        or width * height > MAX_IMAGE_PIXELS
    ):
        raise ValueError("Image dimensions exceed the supported limit.")


def _recognize(image) -> str:
    """Preserve the engine's line order and leave correction to the reviewer."""
    return "\n".join(_engine()(image).txts or ()).strip()


def extract_pages(data: bytes) -> ExtractedDocument:
    """Recognize single images or rendered PDF pages, preserving page order.

    Render all PDF pages so handwritten additions are not omitted just because
    the page also has embedded printed text. No upload is saved to disk.
    """
    validate_upload(data)
    texts = []
    if data.startswith(b"%PDF-"):
        import pypdfium2 as pdfium
        from pypdf import PdfReader

        if PdfReader(BytesIO(data)).is_encrypted:
            raise ValueError("Encrypted documents are unsupported.")
        with closing(pdfium.PdfDocument(data)) as document:
            if not 1 <= len(document) <= MAX_DOCUMENT_PAGES:
                raise ValueError("Document page limit exceeded.")
            for index in range(len(document)):
                with closing(document[index]) as page:
                    width, height = page.get_size()
                    _check_dimensions(width * 2, height * 2)
                    with closing(page.render(scale=2)) as bitmap:
                        texts.append(_recognize(bitmap.to_pil()))
    else:
        from PIL import Image, ImageOps

        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(BytesIO(data)) as image:
                if (
                    image.format not in {"PNG", "JPEG"}
                    or getattr(image, "n_frames", 1) != 1
                ):
                    raise ValueError("Unsupported image format.")
                _check_dimensions(*image.size)
                oriented = ImageOps.exif_transpose(image)
                # Dropping alpha directly can turn black ink on a transparent
                # background into a solid black image. Flatten onto white first,
                # including palette PNGs whose transparency is stored in metadata.
                if oriented.mode in {"RGBA", "LA"} or "transparency" in oriented.info:
                    rgba = oriented.convert("RGBA")
                    background = Image.new("RGBA", rgba.size, "white")
                    oriented = Image.alpha_composite(background, rgba)
                texts.append(_recognize(oriented.convert("RGB")))
    text = "\n\n".join(texts).strip()
    if not text:
        raise ValueError("No readable text detected.")
    return ExtractedDocument(
        text=text,
        pages=len(texts),
        warnings=[
            f"No text detected on page {index}."
            for index, text in enumerate(texts, 1)
            if not text
        ],
    )


def main() -> int:
    """Use exit codes for safe error mapping; never print document contents on failure."""
    try:
        data = sys.stdin.buffer.read(MAX_UPLOAD_BYTES + 1)
        with redirect_stdout(sys.stderr):
            result = extract_pages(data)
        # The parent parses UTF-8 JSON regardless of the Windows pipe locale.
        sys.stdout.buffer.write(result.model_dump_json().encode("utf-8"))
        return 0
    except ImportError:
        return 2
    except Exception:
        # Malformed native input and recognition failures are reported generically.
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
