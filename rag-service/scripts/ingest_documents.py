
import logging
import time

from pathlib import Path

from app.rag.document_loader import DocumentLoader
from app.rag.text_splitter import TextSplitter
from app.rag.embeddings import EmbeddingModel
from app.rag.vector_store import VectorStore


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def main():

    start_time = time.monotonic()

    base_dir = Path(__file__).resolve().parents[1]
    raw_dir = base_dir / "data" / "raw"

    print("=" * 60)
    print("ORIENTATION RAG - DOCUMENT INGESTION")
    print("=" * 60)

    loader = DocumentLoader()

    documents = loader.load_all(raw_dir)

    pdf_count = sum(
        doc["document_type"] == "pdf"
        for doc in documents
    )

    web_count = sum(
        doc["document_type"] == "web"
        for doc in documents
    )

    print(f"PDF pages: {pdf_count}")
    print(f"Web documents: {web_count}")
    print(f"Total documents: {len(documents)}")

    if not documents:
        print("No documents found.")
        return

    splitter = TextSplitter()

    chunks = splitter.split(documents)

    print(f"Chunks generated: {len(chunks)}")

    if not chunks:
        print("No chunks generated.")
        return

    print("Generating embeddings...")

    embedding_model = EmbeddingModel()

    embeddings = embedding_model.encode(
        [chunk["content"] for chunk in chunks]
    )

    if len(embeddings) != len(chunks):
        raise ValueError("Invalid embeddings count")

    vector_store = VectorStore()

    # Rebuild the index with the new metadata
    print("Rebuilding vector index...")

    vector_store.reset()

    vector_store.add(chunks, embeddings)

    elapsed = time.monotonic() - start_time

    print("=" * 60)
    print("INGESTION SUMMARY")
    print(f"PDF pages: {pdf_count}")
    print(f"Web documents: {web_count}")
    print(f"Total documents: {len(documents)}")
    print(f"Chunks generated: {len(chunks)}")
    print(f"Chunks stored: {vector_store.count()}")
    print(f"Duration: {elapsed:.2f} seconds")
    print("Ingestion completed successfully.")
    print("=" * 60)


if __name__ == "__main__":
    main()
