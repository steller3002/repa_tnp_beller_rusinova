import uuid

from sqlalchemy import ForeignKey, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from common.models.base import Base


class LessonsStudents(Base):
    __tablename__ = "lessons_students"

    lesson_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("lessons.id", ondelete="CASCADE"),
        index=True
    )

    student_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("students.id", ondelete="CASCADE"),
        index=True
    )

    is_paid: Mapped[bool] = mapped_column(Boolean, default=False)