
import truststore

truststore.inject_into_ssl()

import logging
import time

from app.config.web_sources import WEB_SOURCES
from app.scrapers.web_crawler import WebCrawler


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


def main():

    crawler = WebCrawler(
    max_depth=3,
    max_pages=20,
    min_content_length=200
)
    totals = {
        "visited": 0,
        "saved": 0,
        "skipped": 0,
        "errors": 0
    }

    start_time = time.monotonic()

    active_sources = [
        source for source in WEB_SOURCES
        if source["enabled"]
    ]

    logger.info("Active sources: %d", len(active_sources))

    try:
        for index, source in enumerate(active_sources, 1):

            logger.info("=" * 60)

            logger.info(
                "Source [%d/%d]: %s",
                index,
                len(active_sources),
                source["name"]
            )

            try:
                stats = crawler.crawl(source)

                for key in totals:
                    totals[key] += stats.get(key, 0)

            except Exception as error:
                totals["errors"] += 1

                logger.error(
                    "Source error: %s | %s",
                    source["name"],
                    error
                )

    except KeyboardInterrupt:
        logger.warning("Collection stopped by user")

    finally:
        crawler.close()

        elapsed = time.monotonic() - start_time

        logger.info("=" * 60)
        logger.info("COLLECTION SUMMARY")
        logger.info("Total visited: %d", totals["visited"])
        logger.info("Total saved: %d", totals["saved"])
        logger.info("Total skipped: %d", totals["skipped"])
        logger.info("Total errors: %d", totals["errors"])
        logger.info("Duration: %.2f seconds", elapsed)


if __name__ == "__main__":
    main()
