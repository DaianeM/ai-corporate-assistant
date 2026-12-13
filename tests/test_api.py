
from contextlib import contextmanager
from unittest.mock import AsyncMock, patch
from uuid import uuid4

from fastapi.testclient import TestClient

from api import app
from database import SessionLocal
from models import Conversation, Message, User
from services.conversation_service import ConversationService
from services.security import hash_password
from services.token_service import create_access_token
from exceptions.ai_exceptions import (
    AIServiceError,
    RetrievalServiceError
)

client = TestClient(app)

OWNER_MESSAGE = "Mensagem exclusiva do usuário A."
FOREIGN_MESSAGE = "Tentativa de acesso do usuário B."


def _authorization(token):
    return {
        "Authorization": f"Bearer {token}"
    }


def _cleanup_isolated_data(user_a_id, user_b_id, conversation_id):
    cleanup_db = SessionLocal()

    try:
        if conversation_id is not None:
            cleanup_db.query(Message).filter(
                Message.conversation_id == conversation_id
            ).delete(synchronize_session=False)

            cleanup_db.query(Conversation).filter(
                Conversation.id == conversation_id
            ).delete(synchronize_session=False)

        user_ids = [
            user_id
            for user_id in (user_a_id, user_b_id)
            if user_id is not None
        ]

        if user_ids:
            cleanup_db.query(User).filter(
                User.id.in_(user_ids)
            ).delete(synchronize_session=False)

        cleanup_db.commit()

    finally:
        cleanup_db.close()


@contextmanager
def isolated_conversation():
    db = SessionLocal()
    user_a_id = None
    user_b_id = None
    conversation_id = None

    user_a = User(
        email=f"owner-{uuid4()}@example.com",
        hashed_password=hash_password("TestPassword123!")
    )

    user_b = User(
        email=f"other-{uuid4()}@example.com",
        hashed_password=hash_password("TestPassword123!")
    )

    try:
        db.add_all([user_a, user_b])
        db.commit()
        db.refresh(user_a)
        db.refresh(user_b)

        user_a_id = user_a.id
        user_b_id = user_b.id

        conversation = ConversationService.create_conversation(
            db,
            user_a_id
        )
        conversation_id = conversation.id

        db.add(
            Message(
                conversation_id=conversation_id,
                role="user",
                content=OWNER_MESSAGE
            )
        )
        db.commit()

        yield {
            "token_a": create_access_token(user_a_id),
            "token_b": create_access_token(user_b_id),
            "conversation_id": conversation_id
        }

    finally:
        db.close()
        _cleanup_isolated_data(
            user_a_id,
            user_b_id,
            conversation_id
        )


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


def test_owner_can_list_and_read_own_conversation():
    with isolated_conversation() as data:
        headers = _authorization(data["token_a"])

        list_response = client.get(
            "/conversations",
            headers=headers
        )

        assert list_response.status_code == 200

        conversations = list_response.json()

        assert [item["id"] for item in conversations] == [
            data["conversation_id"]
        ]
        assert conversations[0]["title"] == OWNER_MESSAGE

        messages_response = client.get(
            f"/conversations/{data['conversation_id']}/messages",
            headers=headers
        )

        assert messages_response.status_code == 200

        body = messages_response.json()

        assert body["conversation_id"] == data["conversation_id"]
        assert [
            message["content"]
            for message in body["messages"]
        ] == [OWNER_MESSAGE]
        assert body["messages"][0]["role"] == "user"


def test_other_user_cannot_read_conversation_messages():
    with isolated_conversation() as data:
        response = client.get(
            f"/conversations/{data['conversation_id']}/messages",
            headers=_authorization(data["token_b"])
        )

        assert response.status_code == 404
        assert response.json() == {
            "detail": "Conversation not found."
        }
        assert OWNER_MESSAGE not in response.text


def test_other_user_cannot_send_message_to_foreign_conversation():
    with isolated_conversation() as data:
        with patch(
            "api.build_response_graph"
        ) as mock_graph_builder:
            response = client.post(
                f"/conversations/{data['conversation_id']}/messages",
                json={"message": FOREIGN_MESSAGE},
                headers=_authorization(data["token_b"])
            )

        assert response.status_code == 404
        assert response.json() == {
            "detail": "Conversation not found."
        }
        mock_graph_builder.assert_not_called()

        owner_messages = client.get(
            f"/conversations/{data['conversation_id']}/messages",
            headers=_authorization(data["token_a"])
        )

        assert owner_messages.status_code == 200
        assert [
            message["content"]
            for message in owner_messages.json()["messages"]
        ] == [OWNER_MESSAGE]


def test_conversation_list_is_isolated_between_users():
    with isolated_conversation() as data:
        owner_response = client.get(
            "/conversations",
            headers=_authorization(data["token_a"])
        )

        other_response = client.get(
            "/conversations",
            headers=_authorization(data["token_b"])
        )

        assert owner_response.status_code == 200
        assert other_response.status_code == 200

        owner_ids = [
            item["id"]
            for item in owner_response.json()
        ]
        other_ids = [
            item["id"]
            for item in other_response.json()
        ]

        assert data["conversation_id"] in owner_ids
        assert data["conversation_id"] not in other_ids
        assert other_ids == []
