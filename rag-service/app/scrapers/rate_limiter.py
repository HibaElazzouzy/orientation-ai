
import logging
import time

from urllib.parse import urlsplit


logger = logging.getLogger(__name__)


class RateLimiter:

    def __init__(self, delay: float = 3.0):
        self.delay = delay
        self.last_requests = {}

    def wait(self, url: str):

        domain = urlsplit(url).netloc.lower()

        last_request = self.last_requests.get(domain)

        if last_request is not None:

            elapsed = time.monotonic() - last_request
            remaining = self.delay - elapsed

            if remaining > 0:

                logger.info(
                    "Waiting %.2f seconds: %s",
                    remaining,
                    domain
                )

                time.sleep(remaining)

        self.last_requests[domain] = time.monotonic()
