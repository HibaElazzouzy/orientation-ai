
import hashlib

from pathlib import Path

import chromadb


class VectorStore:

    COLLECTION_NAME = "orientation_documents"
    BATCH_SIZE = 100

    def __init__(self):

        path = (
            Path(__file__).resolve().parents[2]
            / "data"
            / "vectorstore"
        )

        self.client = chromadb.PersistentClient(
            path=str(path)
        )

        self.collection = self.create_collection()

    def create_collection(self):

        return self.client.get_or_create_collection(
            name=self.COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
            embedding_function=None
        )

    def generate_id(self, chunk: dict) -> str:

        document_id = (
            chunk.get("document_id")
            or chunk.get("url")
            or chunk["source"]
        )

        key = (
            f"{document_id}:"
            f"{chunk['page']}:"
            f"{chunk['chunk_index']}"
        )

        return hashlib.sha256(
            key.encode("utf-8")
        ).hexdigest()

    def add(self, chunks: list[dict], embeddings: list):

        if not chunks:
            return

        if len(chunks) != len(embeddings):
            raise ValueError("Invalid embeddings count")

        for start in range(0, len(chunks), self.BATCH_SIZE):

            end = start + self.BATCH_SIZE

            batch_chunks = chunks[start:end]
            batch_embeddings = embeddings[start:end]

            ids = []
            documents = []
            metadatas = []

            for chunk in batch_chunks:

                ids.append(self.generate_id(chunk))
                documents.append(chunk["content"])

                metadatas.append({
                    "source": chunk["source"],
                    "page": chunk.get("page", 0),
                    "chunk_index": chunk["chunk_index"],
                    "title": chunk.get("title") or "",
                    "url": chunk.get("url") or "",
                    "source_type": (
                        chunk.get("source_type") or "unknown"
                    ),
                    "document_type": (
                        chunk.get("document_type") or "pdf"
                    ),
                    "category": chunk.get("category") or "",
                    "scraped_at": chunk.get("scraped_at") or "",
                    "document_id": (
                        chunk.get("document_id")
                        or chunk["source"]
                    )
                })

            self.collection.upsert(
                ids=ids,
                documents=documents,
                embeddings=batch_embeddings,
                metadatas=metadatas
            )

            print(
                f"Indexed: {min(end, len(chunks))}"
                f"/{len(chunks)}"
            )

    def reset(self):

        self.client.delete_collection(
            name=self.COLLECTION_NAME
        )

        self.collection = self.create_collection()

    def count(self) -> int:

        return self.collection.count()
