
from pydantic import BaseModel, Field, ConfigDict


class RAGRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    question: str = Field(
        min_length=1,
        max_length=2000
    )

    top_k: int | None = Field(
        default=None,
        ge=1,
        le=20
    )


class RAGSource(BaseModel):

    title: str
    source: str


class RAGResponse(BaseModel):

    success: bool
    question: str
    response: str
    sources: list[RAGSource]
    total_documents: int


class RAGSearchResponse(BaseModel):

    query: str
    context: str
    sources: list[RAGSource]
    total_documents: int


class RAGHealthResponse(BaseModel):

    status: str
    index_name: str
    total_vectors: int
    dimensions: int
    embedding_model: str
