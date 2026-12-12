from functools import lru_cache

from app.rag.pipeline import RAGPipeline
from app.schemas.rag_schema import RAGResponse


@lru_cache(maxsize=1)
def get_pipeline():
    return RAGPipeline()


def generate_response(
    question: str,
    history: list[dict] | None = None
) -> RAGResponse:

    result = get_pipeline().run(
        question,
        history or []
    )

    return RAGResponse(
        answer=result["answer"],
        sources=result["sources"]
    )