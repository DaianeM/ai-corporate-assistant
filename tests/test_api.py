
from unittest.mock import AsyncMock, patch
from uuid import uuid4

from fastapi.testclient import TestClient

from api import app
from database import SessionLocal
from models import Conversation, User
from services.conversation_service import ConversationService
from services.security import hash_password
from services.token_service import create_access_token
from exceptions.ai_exceptions import (
    AIServiceError,
    RetrievalServiceError
)

client = TestClient(app)


def test_send_message_returns_502_when_ai_service_fails():
    db = SessionLocal()

    user = User(
        email=f"test-{uuid4()}@example.com",
        hashed_password=hash_password("TestPassword123!")
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)

        conversation = ConversationService.create_conversation(
            db,
            user.id
        )

        conversation_id = conversation.id
        access_token = create_access_token(user.id)

    finally:
        db.close()

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    try:
        with patch(
            "api.build_response_graph"
        ) as mock_graph_builder:
            mock_graph_builder.return_value.ainvoke = AsyncMock(
                side_effect=AIServiceError(
                    "Failed to communicate with Gemini."
                )
            )

            response = client.post(
                f"/conversations/{conversation_id}/messages",
                json={"message": "O que é RAG?"},
                headers=headers
            )

        assert response.status_code == 502
        assert response.json() == {
            "detail": "The AI service is temporarily unavailable."
        }

    finally:
        cleanup_db = SessionLocal()

        try:
            cleanup_db.query(Conversation).filter(
                Conversation.id == conversation_id
            ).delete()

            cleanup_db.query(User).filter(
                User.id == user.id
            ).delete()

            cleanup_db.commit()

        finally:
            cleanup_db.close()


def test_send_message_returns_503_when_retrieval_service_fails():
    db = SessionLocal()

    user = User(
        email=f"test-{uuid4()}@example.com",
        hashed_password=hash_password("TestPassword123!")
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)

        conversation = ConversationService.create_conversation(
            db,
            user.id
        )

        conversation_id = conversation.id
        access_token = create_access_token(user.id)

    finally:
        db.close()

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    try:
        with patch(
            "api.build_response_graph"
        ) as mock_graph_builder:
            mock_graph_builder.return_value.ainvoke = AsyncMock(
                side_effect=RetrievalServiceError(
                    "Failed to retrieve documents from Qdrant."
                )
            )

            response = client.post(
                f"/conversations/{conversation_id}/messages",
                json={"message": "O que é RAG?"},
                headers=headers
            )

        assert response.status_code == 503
        assert response.json() == {
            "detail": (
                "The document retrieval service is temporarily unavailable."
            )
        }

    finally:
        cleanup_db = SessionLocal()

        try:
            cleanup_db.query(Conversation).filter(
                Conversation.id == conversation_id
            ).delete()

            cleanup_db.query(User).filter(
                User.id == user.id
            ).delete()

            cleanup_db.commit()

        finally:
            cleanup_db.close()
