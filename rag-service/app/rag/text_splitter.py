
from langchain_text_splitters import RecursiveCharacterTextSplitter


class TextSplitter:

    def __init__(self, chunk_size=800, chunk_overlap=150):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""]
        )

    def split(self, documents: list[dict]) -> list[dict]:

        chunks = []

        for document in documents:

            texts = self.splitter.split_text(
                document["content"]
            )

            for index, text in enumerate(texts):

                if not text.strip():
                    continue

                chunks.append({
                    **document,
                    "content": text,
                    "chunk_index": index
                })

        return chunks
