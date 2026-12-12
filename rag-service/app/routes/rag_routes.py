from fastapi import APIRouter

from app.schemas.rag_schema import RAGRequest, RAGResponse
from app.services.rag_service import generate_response


router = APIRouter(
    prefix="/api/rag",
    tags=["RAG"]
)


@router.post("/query", response_model=RAGResponse)
def query(request: RAGRequest):

    history = [
        message.model_dump()
        for message in request.history
    ]

    return generate_response(
        request.question,
        history
    )