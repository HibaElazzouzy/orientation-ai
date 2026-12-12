
import re

from app.rag.retriever import Retriever
from app.rag.generator import Generator


class RAGPipeline:

    def __init__(self):
        self.retriever = Retriever()
        self.generator = Generator()

    def build_search_query(
        self,
        question: str,
        history: list[dict]
    ) -> str:

        user_messages = []

        for message in history:

            if message.get("role") != "user":
                continue

            content = message.get("content", "")

            if isinstance(content, str) and content.strip():
                user_messages.append(content.strip())

        if not user_messages:
            return question

        # Conserver le contexte utilisateur disponible
        context = user_messages[-3:]

        context = [
            message[:600]
            for message in context
        ]

        return (
            f"{question}\n"
            + "\n".join(context)
            + f"\n{question}"
        )

    def build_sources(
        self,
        answer: str,
        passages: list[dict]
    ) -> list[str]:

        cited_indexes = {
            int(index)
            for index in re.findall(
                r"\[(?:Source\s+)?(\d+)\]",
                answer,
                flags=re.IGNORECASE
            )
        }

        sources = []

        for index, passage in enumerate(passages, 1):

            if index not in cited_indexes:
                continue

            source = passage.get("source", "")
            title = passage.get("title") or source
            url = passage.get("url", "")
            page = passage.get("page", 0)

            if url:
                reference = f"{title} - {url}"

            elif page:
                reference = f"{source} - Page {page}"

            else:
                reference = title

            sources.append(
                f"[Source {index}] {reference}"
            )

        return sources

    def run(
        self,
        question: str,
        history: list[dict] | None = None
    ) -> dict:

        question = question.strip()
        history = history or []

        if not question:
            return {
                "answer": "Veuillez saisir une question.",
                "sources": []
            }

        search_query = self.build_search_query(
            question,
            history
        )

        print("\n========== RAG REQUEST ==========")
        print("Question:", question)
        print("History messages:", len(history))

        # Recherche directe et contextualisee
        passages = self.retriever.retrieve(
            question=question,
            contextual_query=search_query,
            top_k=6
        )

        print("Retrieved passages:", len(passages))

        for index, passage in enumerate(passages, 1):

            print(
                f"Source {index}:",
                passage.get("title"),
                "| Type:",
                passage.get("source_type"),
                "| Score:",
                round(passage.get("score", 0), 4)
            )

        answer = self.generator.generate(
            question,
            passages,
            history
        )

        sources = self.build_sources(
            answer,
            passages
        )

        print("Cited sources:", len(sources))
        print("=================================")

        return {
            "answer": answer,
            "sources": sources
        }
