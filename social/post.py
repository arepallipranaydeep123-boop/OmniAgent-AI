from uuid import uuid4

from datetime import datetime

from social.caption import combine_content

from social.instagram import InstagramAdapter


def prepare_post(content, image=None):

    full_caption = combine_content(content)

    if len(full_caption) > 2200:

        raise ValueError(
            "Caption and hashtags are too long."
        )

    return {

        "post_id": str(uuid4()),

        "platform": "instagram",

        "caption": content["caption"],

        "hashtags": content["hashtags"],

        "full_caption": full_caption,

        "image": image,

        "created_at": datetime.now().isoformat(),

        "status": "awaiting_confirmation",

        "published": False
    }


def confirm_post(draft, approved=False):

    if not approved:

        return {
            **draft,
            "status": "cancelled",
            "published": False
        }

    if draft["status"] != "awaiting_confirmation":

        return {
            **draft,
            "status": "invalid_draft",
            "published": False
        }

    adapter = InstagramAdapter()

    result = adapter.open_app()

    return {

        **draft,

        "status": result["status"],

        "launch_result": result,

        "published": False,

        "message": (
            "Instagram launch requested. "
            "Select your photo and paste the "
            "approved caption manually."
        )
    }