from urllib.parse import urlparse, unquote

class Parser:
    def __init__(self, url, playwright_instance):
        print(f'parsing {url}')
        self.page = playwright_instance.page
        self.url = url
        self.parsed_url = urlparse(url)
        path = unquote(self.parsed_url.path or "").rstrip("/")
        self.is_pdf = path.lower().endswith(".pdf")

    def parse_page(self):
        if self.is_pdf:
            return False  # or raise an exception if you want to handle PDFs elsewhere

        self.page.goto(self.url)
        self.page.wait_for_load_state("load")
        print(f"Page loaded: {self.url}")
        return self.page.inner_text("body")
    

    def get_hyperlink(self):
        link_locators = self.page.locator("a")
        count = link_locators.count()

        all_links = []
        for i in range(count):
            link = link_locators.nth(i)
            href = link.get_attribute("href")
            if href:
                absolute_url = self.page.evaluate(
                    "(url) => new URL(url, document.baseURI).href",
                    href
                )
                all_links.append(absolute_url)
        return all_links
