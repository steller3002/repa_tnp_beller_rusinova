import uuid
from datetime import datetime, timezone
from typing import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from common.models import Invitation, TutorsAssistants, User


class InvitationRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> Sequence[Invitation]:
        return self.db.scalars(select(Invitation)).all()

    def get_by_id(self, invitation_id: uuid.UUID) -> Invitation | None:
        return self.db.get(Invitation, invitation_id)

    def get_by_reference(self, reference: str) -> Invitation | None:
        return self.db.scalar(
            select(Invitation).where(Invitation.reference == reference)
        )

    def get_for_tutor(self, tutor_id: uuid.UUID) -> Sequence[Invitation]:
        stmt = (
            select(Invitation)
            .where(Invitation.tutor_id == tutor_id)
            .order_by(Invitation.created_at.desc())
        )
        return self.db.scalars(stmt).all()

    def create_for_tutor(self, tutor_id: uuid.UUID) -> Invitation:
        """cоздаёт одноразовое приглашение"""
        invitation = Invitation(tutor_id=tutor_id)
        self.db.add(invitation)
        self.db.flush()
        return invitation

    def update(self, invitation: Invitation, **fields) -> Invitation:
        for key, value in fields.items():
            setattr(invitation, key, value)
        self.db.flush()
        return invitation

    def remove(self, invitation: Invitation) -> None:
        self.db.delete(invitation)
        self.db.flush()

    def accept(self, reference: str, email: str, password_hash: str,
               assistant_role_id: uuid.UUID) -> User:
        """принимает приглашение"""
        invitation = self.get_by_reference(reference)
        if invitation is None:
            raise ValueError("Приглашение не найдено")
        if invitation.is_used:
            raise ValueError("Приглашение уже использовано")
        if invitation.expires_at < datetime.now(timezone.utc):
            raise ValueError("Срок действия приглашения истёк")

        user = User(email=email, password_hash=password_hash, role_id=assistant_role_id)
        self.db.add(user)
        self.db.flush()

        self.db.add(TutorsAssistants(tutor_id=invitation.tutor_id, assistant_id=user.id))
        invitation.is_used = True
        self.db.flush()
        return user