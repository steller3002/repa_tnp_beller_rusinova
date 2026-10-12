from sqlalchemy import String
from sqlalchemy.orm import mapped_column, Mapped

from common.models.base import Base


class Roles(Base):
    __tablename__ = "roles"

    title: Mapped[str] = mapped_column(String, unique=True)