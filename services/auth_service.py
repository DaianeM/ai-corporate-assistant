from sqlalchemy.orm import Session

from models import User
from schemas.user import UserCreate
from services.security import hash_password, verify_password


class AuthService:

    @staticmethod
    def create_user(
        db: Session,
        user_data: UserCreate
    ) -> User:
        existing_user = db.query(User).filter(
            User.email == user_data.email
        ).first()

        if existing_user:
            raise ValueError("Email already registered.")

        user = User(
            email=user_data.email,
            hashed_password=hash_password(user_data.password)
        )

        try:
            db.add(user)
            db.commit()
            db.refresh(user)
        except Exception:
            db.rollback()
            raise

        return user

    @staticmethod
    def authenticate_user(
        db: Session,
        email: str,
        password: str
    ) -> User | None:
        user = db.query(User).filter(
            User.email == email
        ).first()

        if not user:
            return None

        if not verify_password(password, user.hashed_password):
            return None

        return user