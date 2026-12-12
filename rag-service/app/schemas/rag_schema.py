from typing import Literal

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(
        ...,
        min_length=1,
        max_length=20000
    )


class RAGRequest(BaseModel):
    question: str = Field(..., min_length=1)

    history: list[ChatMessage] = Field(
        default_factory=list,
        max_length=6
    )


class RAGResponse(BaseModel):
    answer: str
    sources: list[str] = Field(default_factory=list)