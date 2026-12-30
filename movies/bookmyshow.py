import json

from pathlib import Path

from datetime import date, timedelta

from movies.models import MovieShow

from adapters.android_adapter import AndroidAdapter


DATA_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "movie_shows.json"
)


class BookMyShowAdapter:

    def load_shows(self):

        with open(
            DATA_PATH,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        shows = []

        for item in data:

            item = item.copy()

            offset = item.pop("day_offset")

            item["show_date"] = (
                date.today()
                + timedelta(days=offset)
            ).isoformat()

            show = MovieShow.model_validate(item)

            shows.append(
                show.model_dump(mode="json")
            )

        return shows

    def search_movies(self, city):

        city = city.lower().strip()

        shows = self.load_shows()

        return [
            show
            for show in shows
            if show["city"].lower() == city
        ]

    def open_app(self):

        adapter = AndroidAdapter("bookmyshow")

        return adapter.open_app()