from urllib.parse import quote_plus

from adapters.base import BaseAdapter
from adapters.registry import AppConfig
from tools.launcher import launch_website
from security.permissions import (
    requires_confirmation
)


class WebAdapter(BaseAdapter):

    def __init__(self, config: AppConfig):

        self.config = config

    def open_app(self) -> dict:

        result = launch_website(
            self.config.url
        )

        result["application"] = (
            self.config.name
        )

        return result

    def search(self, query: str) -> dict:

        if not query or not query.strip():

            return {
                "status": "missing_information",
                "message": "Search query is required."
            }

        if not self.config.search_url:

            return {
                "status": "manual_search_required",
                "application": self.config.name,
                "query": query,
                "url": self.config.url,
                "message": (
                    "Direct search is not implemented "
                    "for this application."
                )
            }

        encoded_query = quote_plus(query)

        url = self.config.search_url.format(
            query=encoded_query
        )

        result = launch_website(url)

        result["application"] = self.config.name

        result["query"] = query

        return result

    def prepare(self, task: dict) -> dict:

        return {
            "application": self.config.name,
            "action": task.get("action"),
            "query": task.get("query"),
            "quantity": task.get("quantity"),
            "budget": task.get("budget"),
            "details": task.get("details", {}),
            "status": "draft_prepared",
            "requires_confirmation":
                requires_confirmation(
                    task.get("action", "")
                ),
            "external_action_executed": False
        }