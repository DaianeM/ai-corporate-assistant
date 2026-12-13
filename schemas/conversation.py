from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ConversationResponse(BaseModel):
    id: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ConversationCreatedResponse(BaseModel):
    conversation_id: str
    message: str


class ConversationListItem(BaseModel):
    id: str
    title: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
