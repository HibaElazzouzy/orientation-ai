import json
import hashlib

from pathlib import Path
from datetime import datetime, timezone


class DataSaver:

    def __init__(self):
        self.base_dir = Path(__file__).resolve().parents[2] / "data"

        self.html_dir = self.base_dir / "raw" / "html"
        self.json_dir = self.base_dir / "raw" / "json"

        self.html_dir.mkdir(parents=True, exist_ok=True)
        self.json_dir.mkdir(parents=True, exist_ok=True)

    def generate_id(self, url: str) -> str:
        return hashlib.sha256(url.encode("utf-8")).hexdigest()

    def save(self, source: dict, url: str,
             html: str, extracted_data: dict) -> dict:

        document_id = self.generate_id(url)

        metadata = {
            "id": document_id,
            "source_id": source["id"],
            "source_name": source["name"],
            "source_type": source["source_type"],
            "category": source["category"],
            "url": url,
            "title": extracted_data["title"],
            "content": extracted_data["content"],
            "scraped_at": datetime.now(timezone.utc).isoformat()
        }

        # Save raw HTML
        html_path = self.html_dir / f"{document_id}.html"
        html_path.write_text(html, encoding="utf-8")

        # Save extracted content and metadata
        json_path = self.json_dir / f"{document_id}.json"

        with json_path.open("w", encoding="utf-8") as file:
            json.dump(metadata, file, ensure_ascii=False, indent=4)

        return metadata