import os
import webbrowser

from urllib.parse import urlencode

from dotenv import load_dotenv
from googleapiclient.discovery import build


load_dotenv()


class YouTubeAgent:

    def __init__(self):

        self.api_key = os.getenv(
            "YOUTUBE_API_KEY"
        )

    def search_videos(
        self,
        query,
        max_results=5
    ):

        if not query.strip():
            raise ValueError("Enter a search query.")

        if not self.api_key:
            raise ValueError(
                "YouTube API key is missing."
            )

        max_results = max(
            1,
            min(max_results, 25)
        )

        youtube = build(
            "youtube",
            "v3",
            developerKey=self.api_key,
            cache_discovery=False
        )

        response = youtube.search().list(

            part="snippet",

            q=query,

            type="video",

            maxResults=max_results,

            regionCode="IN",

            order="relevance"

        ).execute()

        videos = []

        for item in response.get("items", []):

            video_id = item["id"]["videoId"]

            snippet = item["snippet"]

            videos.append({

                "video_id": video_id,

                "title": snippet["title"],

                "channel": snippet["channelTitle"],

                "description": snippet["description"],

                "published_at": snippet["publishedAt"],

                "thumbnail": snippet[
                    "thumbnails"
                ]["medium"]["url"],

                "url": (
                    "https://www.youtube.com/watch?v="
                    + video_id
                )
            })

        return videos

    def search_url(self, query):

        return (
            "https://www.youtube.com/results?"
            + urlencode({
                "search_query": query
            })
        )

    def open_search(self, query):

        url = self.search_url(query)

        return webbrowser.open(url, new=2)