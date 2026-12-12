
import logging
import multiprocessing

import trafilatura

from bs4 import BeautifulSoup


logger = logging.getLogger(__name__)


def extract_content(html: str, connection):

    try:
        soup = BeautifulSoup(html, "lxml")

        title = (
            soup.title.get_text(strip=True)
            if soup.title else ""
        )

        content = trafilatura.extract(
            html,
            include_comments=False,
            include_tables=True,
            include_links=False,
            favor_recall=False
        )

        connection.send({
            "title": title,
            "content": content or ""
        })

    except Exception:
        connection.send({
            "title": "",
            "content": ""
        })

    finally:
        connection.close()


class ContentExtractor:

    EXTRACTION_TIMEOUT = 20

    def extract(self, html: str) -> dict:

        logger.info("Extracting page content")

        context = multiprocessing.get_context("spawn")

        receiver, sender = context.Pipe(duplex=False)

        process = context.Process(
            target=extract_content,
            args=(html, sender)
        )

        try:
            process.start()
            sender.close()

            if receiver.poll(self.EXTRACTION_TIMEOUT):
                result = receiver.recv()

                logger.info("Extraction completed")

                return result

            logger.warning("Extraction timeout")

        except Exception as error:
            logger.warning("Extraction failed: %s", error)

        finally:
            receiver.close()
            sender.close()

            if process.pid is not None:
                if process.is_alive():
                    process.terminate()

                process.join(timeout=2)

                if process.is_alive():
                    process.kill()
                    process.join()

                process.close()

        return {
            "title": "",
            "content": ""
        }
