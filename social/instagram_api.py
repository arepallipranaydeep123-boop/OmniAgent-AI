import os
import time
import requests

from urllib.parse import urlparse

from dotenv import load_dotenv


load_dotenv()


class InstagramAPI:

    def __init__(self):

        self.token = os.getenv(
            "INSTAGRAM_ACCESS_TOKEN"
        )

        self.user_id = os.getenv(
            "INSTAGRAM_USER_ID"
        )

        self.version = os.getenv(
            "INSTAGRAM_API_VERSION"
        )

        if not all([
            self.token,
            self.user_id,
            self.version
        ]):

            raise ValueError(
                "Instagram API configuration is missing."
            )

        self.base_url = (
            f"https://graph.instagram.com/"
            f"{self.version}"
        )

        self.headers = {
            "Authorization": f"Bearer {self.token}"
        }

    def create_media(self, image_url, caption):

        if urlparse(image_url).scheme != "https":

            raise ValueError(
                "A public HTTPS image URL is required."
            )

        if len(caption) > 2200:

            raise ValueError("Caption is too long.")

        response = requests.post(

            f"{self.base_url}/{self.user_id}/media",

            headers=self.headers,

            data={
                "image_url": image_url,
                "caption": caption
            },

            timeout=30
        )

        response.raise_for_status()

        return response.json()

    def wait_until_ready(self, creation_id):

        for _ in range(20):

            response = requests.get(

                f"{self.base_url}/{creation_id}",

                headers=self.headers,

                params={
                    "fields": "status_code"
                },

                timeout=30
            )

            response.raise_for_status()

            status = response.json().get(
                "status_code"
            )

            if status == "FINISHED":

                return

            if status in [
                "ERROR", "EXPIRED"
            ]:

                raise RuntimeError(
                    f"Media processing failed: {status}"
                )

            time.sleep(3)

        raise TimeoutError(
            "Media processing did not finish."
        )

    def publish_media(
        self,
        creation_id,
        approved=False
    ):

        if not approved:

            return {
                "status": "approval_required",
                "published": False
            }

        self.wait_until_ready(creation_id)

        response = requests.post(

            f"{self.base_url}/{self.user_id}/media_publish",

            headers=self.headers,

            data={
                "creation_id": creation_id
            },

            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        return {
            "status": "published",
            "published": True,
            "media_id": data["id"]
        }