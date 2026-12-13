from uuid import uuid4

from fastapi.testclient import TestClient

from api import app
from database import SessionLocal
from models import Conversation, User
from services.conversation_service import ConversationService
from services.security import hash_password
from services.token_service import create_access_token


client = TestClient(app)


def test_register_and_login_user():
    email = f"test-{uuid4()}@example.com"
    password = "TestPassword123!"

    try:
        register_response = client.post(
            "/auth/register",
            json={
                "email": email,
                "password": password
            }
        )

        assert register_response.status_code == 201
        assert register_response.json()["email"] == email
        assert "hashed_password" not in register_response.json()

        login_response = client.post(
            "/auth/login",
            json={
                "email": email,
                "password": password
            }
        )

        assert login_response.status_code == 200

        token_data = login_response.json()

        assert token_data["token_type"] == "bearer"
        assert token_data["access_token"]

    finally:
        db = SessionLocal()

        try:
            db.query(User).filter(
                User.email == email
            ).delete()

            db.commit()

        finally:
            db.close()


def test_user_cannot_access_another_users_conversation():
    db = SessionLocal()

    first_user = User(
        email=f"first-{uuid4()}@example.com",
        hashed_password=hash_password("Password123!")
    )

    second_user = User(
        email=f"second-{uuid4()}@example.com",
        hashed_password=hash_password("Password123!")
    )

    try:
        db.add_all([first_user, second_user])
        db.commit()

        db.refresh(first_user)
        db.refresh(second_user)

        first_user_id = first_user.id
        second_user_id = second_user.id

        conversation = ConversationService.create_conversation(
            db,
            first_user_id
        )

        conversation_id = conversation.id
        token = create_access_token(second_user_id)

    finally:
        db.close()

    try:
        response = client.get(
            f"/conversations/{conversation_id}/messages",
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        assert response.status_code == 404

    finally:
        cleanup_db = SessionLocal()

        try:
            cleanup_db.query(Conversation).filter(
                Conversation.id == conversation_id
            ).delete()

            cleanup_db.query(User).filter(
                User.id.in_([first_user_id, second_user_id])
            ).delete(synchronize_session=False)

            cleanup_db.commit()

        finally:
            cleanup_db.close()


def test_register_user_with_existing_email():
    email = f"duplicate-{uuid4()}@example.com"
    password = "TestPassword123!"

    try:
        first_response = client.post(
            "/auth/register",
            json={
                "email": email,
                "password": password
            }
        )

        assert first_response.status_code == 201

        second_response = client.post(
            "/auth/register",
            json={
                "email": email,
                "password": password
            }
        )

        assert second_response.status_code == 409

    finally:
        db = SessionLocal()

        try:
            db.query(User).filter(
                User.email == email
            ).delete()

            db.commit()

        finally:
            db.close()


def test_get_authenticated_user():
    email = f"me-{uuid4()}@example.com"
    password = "TestPassword123!"

    try:
        register_response = client.post(
            "/auth/register",
            json={
                "email": email,
                "password": password
            }
        )

        assert register_response.status_code == 201
        user_id = register_response.json()["id"]

        login_response = client.post(
            "/auth/login",
            json={
                "email": email,
                "password": password
            }
        )

        assert login_response.status_code == 200
        token = login_response.json()["access_token"]

        me_response = client.get(
            "/auth/me",
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        assert me_response.status_code == 200

        user_data = me_response.json()

        assert user_data["id"] == user_id
        assert user_data["email"] == email
        assert "hashed_password" not in user_data
        assert "password" not in user_data

        ignored_id_response = client.get(
            "/auth/me",
            params={"user_id": str(uuid4())},
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        assert ignored_id_response.status_code == 200
        assert ignored_id_response.json()["id"] == user_id

        missing_token_response = client.get("/auth/me")

        assert missing_token_response.status_code in (401, 403)

        invalid_token_response = client.get(
            "/auth/me",
            headers={
                "Authorization": "Bearer invalid-token"
            }
        )

        assert invalid_token_response.status_code == 401

    finally:
        db = SessionLocal()

        try:
            db.query(User).filter(
                User.email == email
            ).delete()

            db.commit()

        finally:
            db.close()


def test_login_with_incorrect_password():
    email = f"invalid-{uuid4()}@example.com"
    password = "TestPassword123!"

    try:
        register_response = client.post(
            "/auth/register",
            json={
                "email": email,
                "password": password
            }
        )

        assert register_response.status_code == 201

        login_response = client.post(
            "/auth/login",
            json={
                "email": email,
                "password": "WrongPassword123!"
            }
        )

        assert login_response.status_code == 401

    finally:
        db = SessionLocal()

        try:
            db.query(User).filter(
                User.email == email
            ).delete()

            db.commit()

        finally:
            db.close()