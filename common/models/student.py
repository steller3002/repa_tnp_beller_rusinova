from sqlalchemy import String, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column

from common.models.base import Base


class Student(Base):
    __tablename__ = "students"

    name: Mapped[str] = mapped_column(String)
    contacts: Mapped[str | None] = mapped_column(String)
    info: Mapped[str | None] = mapped_column(Text)
    rate: Mapped[int] = mapped_column(Integer)