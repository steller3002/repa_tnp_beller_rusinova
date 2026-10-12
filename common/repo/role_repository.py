import uuid
from typing import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from common.models import Roles


class RoleRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> Sequence[Roles]:
        return self.db.scalars(select(Roles)).all()

    def get_by_id(self, role_id: uuid.UUID) -> Roles | None:
        return self.db.get(Roles, role_id)

    def get_by_title(self, title: str) -> Roles | None:
        return self.db.scalar(select(Roles).where(Roles.title == title))

    def add(self, role: Roles) -> Roles:
        self.db.add(role)
        self.db.flush()
        return role

    def update(self, role: Roles, **fields) -> Roles:
        for key, value in fields.items():
            setattr(role, key, value)
        self.db.flush()
        return role

    def remove(self, role: Roles) -> None:
        self.db.delete(role)
        self.db.flush()