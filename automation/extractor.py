class PageExtractor:

    def __init__(self, page):

        self.page = page


    def extract_title(self):

        return self.page.title()


    def extract_text(self, limit=4000):

        text = self.page.locator(
            "body"
        ).inner_text()

        return text[:limit]


    def extract_headings(self):

        headings = self.page.locator(
            "h1, h2, h3"
        ).all_inner_texts()

        return headings[:20]


    def extract_links(self):

        links = []

        elements = self.page.locator(
            "a[href]"
        )

        count = min(
            elements.count(),
            20
        )

        for index in range(count):

            element = elements.nth(index)

            text = element.inner_text(
                timeout=3000
            ).strip()

            href = element.get_attribute(
                "href"
            )

            if text and href:

                links.append({
                    "text": text,
                    "href": href
                })

        return links


    def extract_page(self):

        return {
            "title": self.extract_title(),
            "url": self.page.url,
            "headings": self.extract_headings(),
            "text": self.extract_text(),
            "links": self.extract_links()
        }