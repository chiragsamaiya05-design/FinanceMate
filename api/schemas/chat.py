from pydantic import BaseModel, Field
from typing import Optional


class ChatRequest(BaseModel):

    user_id: str = Field(
        ...,
        min_length=1,
        description="Unique identifier of the user"
    )

    message: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="User's message to FinanceMate"
    )

    session_id: Optional[str] = Field(
        default=None,
        description="Conversation session identifier"
    )