
import logging

from collections import deque

from app.scrapers.web_scraper import WebScraper
from app.scrapers.content_extractor import ContentExtractor
from app.scrapers.robots_checker import RobotsChecker
from app.scrapers.link_extractor import LinkExtractor
from app.scrapers.link_filter import LinkFilter
from app.scrapers.data_saver import DataSaver
from app.scrapers.rate_limiter import RateLimiter


logger = logging.getLogger(__name__)


class WebCrawler:

    def __init__(
        self,
        max_depth: int = 3,
        max_pages: int = 50,
        min_content_length: int = 200
    ):
        self.max_depth = max_depth
        self.max_pages = max_pages
        self.min_content_length = min_content_length

        self.scraper = WebScraper()
        self.extractor = ContentExtractor()
        self.robots_checker = RobotsChecker()
        self.link_extractor = LinkExtractor()
        self.link_filter = LinkFilter()
        self.saver = DataSaver()
        self.rate_limiter = RateLimiter(delay=3.0)

    def fetch_page(self, url: str) -> str:
        self.rate_limiter.wait(url)

        if not self.robots_checker.is_allowed(url):
            logger.warning("Access denied: %s", url)
            return ""

        self.rate_limiter.wait(url)

        return self.scraper.fetch(url)

    def crawl(self, source: dict) -> dict:

        base_url = self.link_extractor.normalize_url(
            source["url"]
        )

        queue = deque([(base_url, 0)])
        discovered = {base_url}
        visited = set()

        stats = {
            "visited": 0,
            "saved": 0,
            "skipped": 0,
            "errors": 0
        }

        logger.info("Crawling source: %s", source["name"])

        while queue and stats["visited"] < self.max_pages:

            url, depth = queue.popleft()

            if url in visited or depth > self.max_depth:
                continue

            visited.add(url)
            stats["visited"] += 1

            logger.info(
                "Page [%d/%d] | Depth %d | %s",
                stats["visited"],
                self.max_pages,
                depth,
                url
            )

            try:
                html = self.fetch_page(url)

                if not html:
                    stats["skipped"] += 1
                    continue

                # Extract and save relevant content
                data = self.extractor.extract(html)
                content = data.get("content") or ""

                if len(content.strip()) >= self.min_content_length:
                    self.saver.save(source, url, html, data)

                    stats["saved"] += 1

                    logger.info(
                        "Saved: %s",
                        data.get("title", "Untitled")
                    )
                else:
                    stats["skipped"] += 1

                # Discover pages at the next level
                if depth < self.max_depth:

                    links = self.link_extractor.extract(
                        html,
                        url
                    )

                    links = self.link_filter.filter(links)

                    for link in links:

                        if link in discovered:
                            continue

                        discovered.add(link)

                        queue.append((link, depth + 1))

            except Exception as error:
                stats["errors"] += 1

                logger.error(
                    "Page error: %s | %s",
                    url,
                    error
                )

        logger.info(
            "Source completed: %s | %s",
            source["name"],
            stats
        )

        return stats

    def close(self):
        self.scraper.close()
