import base64

from io import BytesIO

from PIL import Image, ImageOps


MAX_IMAGE_PIXELS = 25_000_000


def encode_image(image_path):

    with Image.open(image_path) as image:

        if image.width * image.height > MAX_IMAGE_PIXELS:

            raise ValueError(
                "Image is too large."
            )

        image = ImageOps.exif_transpose(image)

        image = image.convert("RGB")

        image.thumbnail((1600, 1600))

        buffer = BytesIO()

        image.save(

            buffer,

            format="JPEG",

            quality=85
        )

        encoded = base64.b64encode(

            buffer.getvalue()

        ).decode("utf-8")

        return (
            "data:image/jpeg;base64,"
            + encoded
        )