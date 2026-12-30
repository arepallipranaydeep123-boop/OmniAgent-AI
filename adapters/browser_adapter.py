from urllib.parse import quote_plus

from adapters.web_adapter import WebAdapter

from automation.workflows import (
    inspect_website
)


class BrowserAdapter(WebAdapter):

    def __init__(
        self,
        config,
        headless=True
    ):

        super().__init__(config)

        self.headless = headless


    def open_app(self):

        result = inspect_website(
            self.config.url,
            headless=self.headless
        )

        result["application"] = (
            self.config.name
        )

        return result


    def search(self, query: str):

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
                "url": self.config.url
            }

        url = self.config.search_url.format(
            query=quote_plus(query)
        )

        result = inspect_website(
            url,
            headless=self.headless
        )

        result["application"] = (
            self.config.name
        )

        result["query"] = query

        return result