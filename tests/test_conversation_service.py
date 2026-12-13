from datetime import datetime, timedelta, timezone
from uuid import uuid4

from sqlalchemy import event

from database import SessionLocal
from models import Conversation, Message, User
from services.conversation_service import ConversationService
from services.security import hash_password


def _create_user(db):
    user = User(
        email=f"list-{uuid4()}@example.com",
        hashed_password=hash_password("TestPassword123!")
    )
    db.add(user)
    db.flush()

    return user


def _create_conversation(db, user_id, created_at):
    conversation = Conversation(
        user_id=user_id,
        created_at=created_at
    )
    db.add(conversation)
    db.flush()

    return conversation


def _add_message(db, conversation_id, role, content, created_at):
    db.add(
        Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            created_at=created_at
        )
    )


def _cleanup(user_ids, conversation_ids):
    db = SessionLocal()

    try:
        if conversation_ids:
            db.query(Message).filter(
                Message.conversation_id.in_(conversation_ids)
            ).delete(synchronize_session=False)

            db.query(Conversation).filter(
                Conversation.id.in_(conversation_ids)
            ).delete(synchronize_session=False)

        if user_ids:
            db.query(User).filter(
                User.id.in_(user_ids)
            ).delete(synchronize_session=False)

        db.commit()

    finally:
        db.close()


def _count_statements(db, callback):
    statements = []

    def receive(
        conn,
        cursor,
        statement,
        parameters,
        context,
        executemany
    ):
        statements.append(statement)

    event.listen(db.get_bind(), "before_cursor_execute", receive)

    try:
        result = callback()
    finally:
        event.remove(db.get_bind(), "before_cursor_execute", receive)

    return result, statements


def test_list_conversations_titles_order_and_empty_conversations():
    db = SessionLocal()
    user_ids = []
    conversation_ids = []
    base = datetime(2026, 1, 1, tzinfo=timezone.utc)
    long_message = "A" * 60

    try:
        owner = _create_user(db)
        other_user = _create_user(db)
        user_ids.extend([owner.id, other_user.id])

        newest = _create_conversation(
            db,
            owner.id,
            base + timedelta(hours=3)
        )
        oldest = _create_conversation(
            db,
            owner.id,
            base + timedelta(hours=1)
        )
        empty = _create_conversation(
            db,
            owner.id,
            base + timedelta(hours=2)
        )
        assistant_only = _create_conversation(
            db,
            owner.id,
            base + timedelta(hours=4)
        )
        foreign = _create_conversation(
            db,
            other_user.id,
            base + timedelta(hours=5)
        )
        conversation_ids.extend([
            newest.id,
            oldest.id,
            empty.id,
            assistant_only.id,
            foreign.id
        ])

        _add_message(
            db,
            newest.id,
            "assistant",
            "Resposta que não define o título.",
            base
        )
        _add_message(
            db,
            newest.id,
            "user",
            "Segunda mensagem do usuário.",
            base + timedelta(minutes=2)
        )
        _add_message(
            db,
            newest.id,
            "user",
            long_message,
            base + timedelta(minutes=1)
        )
        _add_message(
            db,
            oldest.id,
            "user",
            "Conversa mais antiga.",
            base
        )
        _add_message(
            db,
            assistant_only.id,
            "assistant",
            "Somente o assistente falou.",
            base
        )
        _add_message(
            db,
            foreign.id,
            "user",
            "Conversa de outro usuário.",
            base
        )
        db.commit()

        listed = ConversationService.list_conversations(db, owner.id)

        assert [item["id"] for item in listed] == [
            assistant_only.id,
            newest.id,
            empty.id,
            oldest.id
        ]
        assert listed[0]["title"] == "Nova conversa"
        assert listed[0]["created_at"] == assistant_only.created_at
        assert listed[1]["title"] == "A" * 50
        assert listed[1]["created_at"] == newest.created_at
        assert listed[2]["title"] == "Nova conversa"
        assert listed[3]["title"] == "Conversa mais antiga."
        assert set(listed[0]) == {"id", "title", "created_at"}

    finally:
        db.close()
        _cleanup(user_ids, conversation_ids)


def test_list_conversations_query_count_stays_constant():
    db = SessionLocal()
    user_ids = []
    conversation_ids = []
    base = datetime(2026, 2, 1, tzinfo=timezone.utc)

    try:
        single_user = _create_user(db)
        many_user = _create_user(db)
        single_user_id = single_user.id
        many_user_id = many_user.id
        user_ids.extend([single_user_id, many_user_id])

        single_conversation = _create_conversation(
            db,
            single_user.id,
            base
        )
        conversation_ids.append(single_conversation.id)
        _add_message(
            db,
            single_conversation.id,
            "assistant",
            "Ignorar.",
            base
        )
        _add_message(
            db,
            single_conversation.id,
            "user",
            "Uma conversa.",
            base + timedelta(minutes=1)
        )

        for index in range(6):
            conversation = _create_conversation(
                db,
                many_user.id,
                base + timedelta(minutes=index)
            )
            conversation_ids.append(conversation.id)
            _add_message(
                db,
                conversation.id,
                "assistant",
                f"Resposta {index}.",
                base
            )
            _add_message(
                db,
                conversation.id,
                "user",
                f"Mensagem {index}.",
                base + timedelta(minutes=index)
            )

        db.commit()

        single_result, single_statements = _count_statements(
            db,
            lambda: ConversationService.list_conversations(
                db,
                single_user_id
            )
        )
        many_result, many_statements = _count_statements(
            db,
            lambda: ConversationService.list_conversations(
                db,
                many_user_id
            )
        )

        assert len(single_result) == 1
        assert len(many_result) == 6
        assert len(many_statements) == len(single_statements)
        assert len(many_statements) == 1

    finally:
        db.close()
        _cleanup(user_ids, conversation_ids)
