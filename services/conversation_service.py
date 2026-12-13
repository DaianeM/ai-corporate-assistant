from sqlalchemy import desc, func
from sqlalchemy.orm import Session

from models import Conversation, Message


class ConversationService:

    @staticmethod
    def create_conversation(
        db: Session,
        user_id: str
    ) -> Conversation:
        conversation = Conversation(user_id=user_id)

        try:
            db.add(conversation)
            db.commit()
            db.refresh(conversation)
        except Exception:
            db.rollback()
            raise

        return conversation

    @staticmethod
    def get_conversation(
        db: Session,
        conversation_id: str,
        user_id: str
    ) -> Conversation | None:
        return db.query(Conversation).filter(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id
        ).first()

    @staticmethod
    def get_messages(
        db: Session,
        conversation_id: str,
        user_id: str
    ) -> list[Message]:
        return (
            db.query(Message)
            .join(Conversation)
            .filter(
                Message.conversation_id == conversation_id,
                Conversation.user_id == user_id
            )
            .order_by(Message.created_at.asc())
            .all()
        )

    @staticmethod
    def list_conversations(db: Session, user_id: str):
        ranked_user_messages = (
            db.query(
                Message.conversation_id.label("conversation_id"),
                Message.content.label("content"),
                func.row_number().over(
                    partition_by=Message.conversation_id,
                    order_by=(
                        Message.created_at.asc(),
                        Message.id.asc()
                    )
                ).label("message_rank")
            )
            .join(Conversation, Conversation.id == Message.conversation_id)
            .filter(
                Conversation.user_id == user_id,
                Message.role == "user"
            )
            .subquery()
        )

        first_user_message = (
            db.query(
                ranked_user_messages.c.conversation_id.label(
                    "conversation_id"
                ),
                ranked_user_messages.c.content.label("content")
            )
            .filter(ranked_user_messages.c.message_rank == 1)
            .subquery()
        )

        rows = (
            db.query(
                Conversation.id,
                Conversation.created_at,
                first_user_message.c.content
            )
            .outerjoin(
                first_user_message,
                first_user_message.c.conversation_id == Conversation.id
            )
            .filter(Conversation.user_id == user_id)
            .order_by(desc(Conversation.created_at))
            .all()
        )

        return [
            {
                "id": conversation_id,
                "title": (
                    content[:50]
                    if content is not None
                    else "Nova conversa"
                ),
                "created_at": created_at
            }
            for conversation_id, created_at, content in rows
        ]

    @staticmethod
    def save_messages(
        db: Session,
        conversation_id: str,
        user_id: str,
        user_message: str,
        assistant_response: str
    ) -> None:
        conversation = ConversationService.get_conversation(
            db,
            conversation_id,
            user_id
        )

        if conversation is None:
            raise ValueError("Conversation not found.")

        messages = [
            Message(
                conversation_id=conversation_id,
                role="user",
                content=user_message
            ),
            Message(
                conversation_id=conversation_id,
                role="assistant",
                content=assistant_response
            )
        ]

        try:
            db.add_all(messages)
            db.commit()
        except Exception:
            db.rollback()
            raise