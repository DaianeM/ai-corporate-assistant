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