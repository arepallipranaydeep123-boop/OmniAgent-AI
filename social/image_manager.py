from pathlib import Path
from uuid import uuid4
from io import BytesIO

from PIL import Image, ImageOps


UPLOAD_DIR = (
    Path(__file__).resolve().parent.parent
    / "uploads"
)

UPLOAD_DIR.mkdir(
    parents=True,
    exist_ok=True
)

MAX_SIZE = 10 * 1024 * 1024

Image.MAX_IMAGE_PIXELS = 25_000_000


def save_image(file_bytes):

    if len(file_bytes) > MAX_SIZE:

        raise ValueError(
            "Image must be smaller than 10 MB."
        )

    with Image.open(BytesIO(file_bytes)) as image:

        if image.format not in [
            "JPEG", "PNG", "WEBP"
        ]:

            raise ValueError(
                "Unsupported image format."
            )

        if image.width * image.height > 25_000_000:

            raise ValueError(
                "Image dimensions are too large."
            )

        image = ImageOps.exif_transpose(image)

        image = image.convert("RGB")

        image.thumbnail((1080, 1350))

        filename = f"{uuid4().hex}.jpg"

        path = UPLOAD_DIR / filename

        image.save(
            path,
            format="JPEG",
            quality=95
        )

        return {
            "path": str(path),
            "filename": filename,
            "width": image.width,
            "height": image.height,
            "format": "JPEG",
            "status": "image_ready"
        }