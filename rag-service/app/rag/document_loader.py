
import json
import hashlib
import logging
import re

from pathlib import Path

import pymupdf


logger = logging.getLogger(__name__)


class DocumentLoader:

    MIN_CONTENT_LENGTH = 200

    def clean_text(self, text: str) -> str:
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)

        return text.strip()

    def load_pdf(self, directory: Path) -> list[dict]:

        documents = []

        for file in sorted(directory.glob("*.pdf")):

            try:
                with pymupdf.open(file) as pdf:

                    for index, page in enumerate(pdf):

                        text = self.clean_text(page.get_text())

                        if text:
                            documents.append({
                                "content": text,
                                "source": file.name,
                                "page": index + 1,
                                "title": file.stem,
                                "source_type": "pdf",
                                "document_type": "pdf",
                                "url": ""
                            })

            except Exception as error:
                logger.warning(
                    "PDF loading failed: %s | %s",
                    file.name,
                    error
                )

        return documents

    def load_json(self, directory: Path) -> list[dict]:

        documents = []
        seen_contents = set()

        for file in sorted(directory.glob("*.json")):

            try:
                with file.open("r", encoding="utf-8") as stream:
                    data = json.load(stream)

                content = self.clean_text(
                    data.get("content") or ""
                )

                if len(content) < self.MIN_CONTENT_LENGTH:
                    continue

                # Detect duplicate web content
                normalized_content = re.sub(
                    r"\s+", " ", content
                ).casefold()

                content_hash = hashlib.sha256(
                    normalized_content.encode("utf-8")
                ).hexdigest()

                if content_hash in seen_contents:
                    continue

                seen_contents.add(content_hash)

                title = data.get("title") or ""
                url = data.get("url") or ""

                documents.append({
                    "content": f"{title}\n\n{content}".strip(),
                    "source": data.get("source_name", file.name),
                    "page": 0,
                    "title": title,
                    "url": url,
                    "source_type": data.get(
                        "source_type", "secondary"
                    ),
                    "document_type": "web",
                    "category": data.get("category", ""),
                    "scraped_at": data.get("scraped_at", ""),
                    "document_id": data.get("id", file.stem)
                })

            except Exception as error:
                logger.warning(
                    "JSON loading failed: %s | %s",
                    file.name,
                    error
                )

        return documents

    def load(self, directory: Path) -> list[dict]:

        return (
            self.load_pdf(directory)
            + self.load_json(directory)
        )

    def load_all(self, raw_directory: Path) -> list[dict]:

        pdf_documents = self.load_pdf(
            raw_directory / "pdf"
        )

        web_documents = self.load_json(
            raw_directory / "json"
        )

        logger.info(
            "PDF pages loaded: %d",
            len(pdf_documents)
        )

        logger.info(
            "Web documents loaded: %d",
            len(web_documents)
        )

        return pdf_documents + web_documents
