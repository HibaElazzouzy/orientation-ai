
import logging

from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

import requests


logger = logging.getLogger(__name__)


class RobotsChecker:

    CONNECT_TIMEOUT = 5
    READ_TIMEOUT = 10

    def __init__(self, user_agent="OrientationRAGBot"):
        self.user_agent = user_agent
        self.cache = {}

    def is_allowed(self, url: str) -> bool:

        parsed_url = urlsplit(url)

        robots_url = (
            f"{parsed_url.scheme}://"
            f"{parsed_url.netloc}/robots.txt"
        )

        if robots_url not in self.cache:

            logger.info("Checking robots.txt: %s", robots_url)

            # Deny access until robots.txt is validated
            self.cache[robots_url] = None

            try:
                with requests.get(
                    robots_url,
                    headers={
                        "User-Agent": self.user_agent
                    },
                    timeout=(
                        self.CONNECT_TIMEOUT,
                        self.READ_TIMEOUT
                    ),
                    allow_redirects=False
                ) as response:

                    if response.status_code != 200:
                        logger.warning(
                            "Robots.txt unavailable: %s (HTTP %s)",
                            robots_url,
                            response.status_code
                        )
                        return False

                    parser = RobotFileParser()
                    parser.set_url(robots_url)
                    parser.parse(response.text.splitlines())

                    self.cache[robots_url] = parser

                    logger.info(
                        "Robots.txt cached: %s",
                        robots_url
                    )

            except requests.RequestException as error:
                logger.warning(
                    "Robots.txt error: %s",
                    error
                )
                return False

        parser = self.cache[robots_url]

        if parser is None:
            return False

        allowed = parser.can_fetch(
            self.user_agent,
            url
        )

        logger.info(
            "Robots access %s: %s",
            "allowed" if allowed else "denied",
            url
        )

        return allowed
