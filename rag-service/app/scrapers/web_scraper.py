
import logging
import time
import requests

from app.scrapers.base_scraper import BaseScraper


logger = logging.getLogger(__name__)


class WebScraper(BaseScraper):

    CONNECT_TIMEOUT = 10
    READ_TIMEOUT = 15
    MAX_DOWNLOAD_TIME = 30
    MAX_CONTENT_SIZE = 3 * 1024 * 1024

    def __init__(self):
        self.session = requests.Session()

        self.session.headers.update({
            "User-Agent": "OrientationRAGBot/1.0",
            "Accept": "text/html,application/xhtml+xml",
            "Accept-Language": "fr,ar;q=0.9,en;q=0.8"
        })

    def fetch(self, url: str) -> str:

        start_time = time.monotonic()

        try:
            logger.info("Downloading: %s", url)

            with self.session.get(
                url,
                timeout=(
                    self.CONNECT_TIMEOUT,
                    self.READ_TIMEOUT
                ),
                allow_redirects=False,
                stream=True
            ) as response:

                if 300 <= response.status_code < 400:
                    logger.warning("Redirect blocked: %s", url)
                    return ""

                response.raise_for_status()

                content_type = response.headers.get(
                    "Content-Type", ""
                ).lower()

                if not any(
                    mime in content_type
                    for mime in (
                        "text/html",
                        "application/xhtml+xml"
                    )
                ):
                    logger.warning("Unsupported content: %s", url)
                    return ""

                content = bytearray()

                # Limit download duration and size
                for chunk in response.iter_content(chunk_size=8192):

                    if time.monotonic() - start_time > self.MAX_DOWNLOAD_TIME:
                        logger.warning("Download too long: %s", url)
                        return ""

                    if not chunk:
                        continue

                    content.extend(chunk)

                    if len(content) > self.MAX_CONTENT_SIZE:
                        logger.warning("Page too large: %s", url)
                        return ""

                encoding = response.encoding or "utf-8"

                logger.info("Download completed: %s", url)

                return content.decode(
                    encoding,
                    errors="replace"
                )

        except requests.exceptions.Timeout:
            logger.warning("Request timeout: %s", url)

        except requests.exceptions.ConnectionError:
            logger.warning("Connection failed: %s", url)

        except requests.exceptions.HTTPError as error:
            logger.warning("HTTP error: %s", error)

        except requests.RequestException as error:
            logger.warning("Request failed: %s", error)

        return ""

    def close(self):
        self.session.close()
