import os

from fastapi import FastAPI, HTTPException, Depends, status
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session
from database import get_db
from exceptions.ai_exceptions import (
    AIServiceError,
    RetrievalServiceError
)
from models import User
from dependencies import get_current_user

from schemas.conversation import ConversationCreatedResponse, ConversationListItem
from schemas.message import MessageHistoryResponse
from schemas.message import ChatResponse
from schemas.user import UserCreate, UserLogin, UserResponse

from services.conversation_service import ConversationService
from services.auth_service import AuthService
from services.token_service import create_access_token
from agents.response_graph import build_response_graph
from fastapi.middleware.cors import CORSMiddleware

DEFAULT_CORS_ORIGIN = "http://localhost:5173"


def parse_cors_origins(value: str | None) -> list[str]:
    if value is None or not value.strip():
        return [DEFAULT_CORS_ORIGIN]

    origins = [
        origin.strip()
        for origin in value.split(",")
        if origin.strip()
    ]

    if not origins:
        return [DEFAULT_CORS_ORIGIN]

    if "*" in origins:
        raise ValueError(
            "CORS_ORIGINS cannot include '*' when allow_credentials is enabled."
        )

    return origins


cors_origins = parse_cors_origins(os.getenv("CORS_ORIGINS"))

app = FastAPI(
    title="Corporate AI Assistant",
    description="API do assistente corporativo inteligente.",
    version="1.0.0",
    telemetry={"logs": False}
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=4000,
        description="Mensagem enviada pelo usuário."
    )

    @field_validator("message", mode="before")
    @classmethod
    def validate_message(cls, value: str) -> str:
        if isinstance(value, str):
            return value.strip()
        return value

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "API is running"
    }

@app.post(
    "/auth/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    try:
        return AuthService.create_user(db, user_data)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        ) from error

@app.post("/auth/login")
def login_user(
    user_data: UserLogin,
    db: Session = Depends(get_db)
):
    user = AuthService.authenticate_user(
        db,
        user_data.email,
        user_data.password
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    access_token = create_access_token(user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@app.get("/auth/me", response_model=UserResponse)
def get_authenticated_user(
    current_user: User = Depends(get_current_user)
):
    return current_user

@app.post("/conversations", response_model=ConversationCreatedResponse)
def create_conversation(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = ConversationService.create_conversation(
        db,
        current_user.id
    )

    return {
        "conversation_id": conversation.id,
        "message": "Conversation created successfully."
    }

@app.get(
    "/conversations",
    response_model=list[ConversationListItem]
)
def list_conversations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return ConversationService.list_conversations(
        db,
        current_user.id
    )

@app.post(
    "/conversations/{conversation_id}/messages",
    response_model=ChatResponse
)

async def send_message(
    conversation_id: str,
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = ConversationService.get_conversation(
        db,
        conversation_id,
        current_user.id
    )

    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    previous_messages = ConversationService.get_messages(
        db,
        conversation_id,
        current_user.id
    )

    try:
        graph = build_response_graph()

        result = await graph.ainvoke({
            "history": previous_messages,
            "user_message": request.message
        })

        response = result["response"]

    except AIServiceError as error:
        raise HTTPException(
            status_code=502,
            detail="The AI service is temporarily unavailable."
        ) from error

    except RetrievalServiceError as error:
        raise HTTPException(
            status_code=503,
            detail="The document retrieval service is temporarily unavailable."
        ) from error


    ConversationService.save_messages(
        db,
        conversation_id,
        current_user.id,
        request.message,
        response.answer
    )

    return {
        "conversation_id": conversation_id,
        "message": request.message,
        "response": response
    }

@app.get(
    "/conversations/{conversation_id}/messages",
    response_model=MessageHistoryResponse
)
def get_conversation_messages(
    conversation_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = ConversationService.get_conversation(
        db,
        conversation_id,
        current_user.id
    )

    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    messages = ConversationService.get_messages(
        db,
        conversation_id,
        current_user.id
    )

    return {
        "conversation_id": conversation_id,
        "messages": messages
    }