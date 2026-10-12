import uuid
from typing import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from common.models import TutorsAssistants, User


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> Sequence[User]:
        return self.db.scalars(select(User)).all()

    def get_by_id(self, user_id: uuid.UUID) -> User | None:
        return self.db.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email))

    def get_assistants(self, tutor_id: uuid.UUID) -> Sequence[User]:
        stmt = (
            select(User)
            .join(TutorsAssistants, TutorsAssistants.assistant_id == User.id)
            .where(TutorsAssistants.tutor_id == tutor_id)
            .order_by(User.email)
        )
        return self.db.scalars(stmt).all()

    def get_tutor_id(self, assistant_id: uuid.UUID) -> uuid.UUID | None:
        return self.db.scalar(
            select(TutorsAssistants.tutor_id)
            .where(TutorsAssistants.assistant_id == assistant_id)
        )

    def add(self, user: User) -> User:
        self.db.add(user)
        self.db.flush()
        return user

    def update(self, user: User, **fields) -> User:
        for key, value in fields.items():
            setattr(user, key, value)
        self.db.flush()
        return user

    def remove(self, user: User) -> None:
        self.db.delete(user)
        self.db.flush()