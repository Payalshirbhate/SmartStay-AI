from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=2000
    )

    session_id: str = Field(
        min_length=1,
        max_length=100
    )

    client_id: str = Field(
        min_length=1,
        max_length=100
    )


class ChatResponse(BaseModel):
    answer: str

    intent: str = "hotel_information"

    sources: list[str] = Field(default_factory=list)

    retrieved_sources: list[str] = Field(default_factory=list)

    data: dict | None = None

    requires_confirmation: bool = False