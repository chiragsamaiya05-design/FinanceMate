from typing import Any, Optional

from pydantic import BaseModel


class UsageInfo(BaseModel):
    daily_remaining: int
    monthly_remaining: int


class ChatResponse(BaseModel):
    status: str
    intent: Optional[str] = None
    message: str
    session_id: Optional[str] = None
    data: Optional[dict[str, Any]] = None
    usage: Optional[UsageInfo] = None