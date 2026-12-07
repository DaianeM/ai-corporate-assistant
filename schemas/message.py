from datetime import datetime
from pydantic import BaseModel, ConfigDict
from schemas.ai_response import AIResponse

class MessageResponse(BaseModel):
    id: str
    role: str
    content: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class MessageHistoryResponse(BaseModel):
    conversation_id: str
    messages: list[MessageResponse]

class ChatResponse(BaseModel):
    conversation_id: str
    message: str
    response: AIResponse