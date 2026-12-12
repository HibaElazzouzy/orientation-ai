
from urllib.parse import (
    urljoin,
    urlsplit,
    urlunsplit,
    urldefrag,
    parse_qsl,
    urlencode
)

from bs4 import BeautifulSoup


class LinkExtractor:

    EXCLUDED_EXTENSIONS = (
        ".pdf", ".jpg", ".jpeg", ".png",
        ".gif", ".svg", ".webp", ".ico",
        ".zip", ".rar", ".doc", ".docx",
        ".xls", ".xlsx", ".ppt", ".pptx",
        ".mp4", ".mp3", ".css", ".js"
    )

    TRACKING_PARAMETERS = (
        "fbclid", "gclid", "msclkid"
    )

    def normalize_url(self, url: str) -> str:
        url, _ = urldefrag(url)
        parsed = urlsplit(url)

        # Remove tracking parameters
        query_params = [
            (key, value)
            for key, value in parse_qsl(
                parsed.query,
                keep_blank_values=True
            )
            if not key.lower().startswith("utm_")
            and key.lower() not in self.TRACKING_PARAMETERS
        ]

        return urlunsplit((
            parsed.scheme.lower(),
            parsed.netloc.lower(),
            parsed.path or "/",
            urlencode(query_params),
            ""
        ))

    def extract(self, html: str, base_url: str) -> list[str]:
        soup = BeautifulSoup(html, "lxml")

        base_domain = urlsplit(base_url).netloc.lower()
        normalized_base = self.normalize_url(base_url)

        links = set()

        for tag in soup.find_all("a", href=True):
            href = tag["href"].strip()

            if not href or href.startswith("#"):
                continue

            url = urljoin(base_url, href)
            url = self.normalize_url(url)

            parsed_url = urlsplit(url)

            if parsed_url.scheme not in ("http", "https"):
                continue

            # Keep links from the same domain
            if parsed_url.netloc != base_domain:
                continue

            if parsed_url.path.lower().endswith(
                self.EXCLUDED_EXTENSIONS
            ):
                continue

            if url == normalized_base:
                continue

            links.add(url)

        return sorted(links)
