from pydantic import BaseModel


class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None


class ChatResponse(BaseModel):
    success: bool
    data: dict | None = None
    error: str | None = None
    session_id: str
