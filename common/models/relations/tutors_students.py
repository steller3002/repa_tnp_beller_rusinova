import uuid

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from common.models.base import Base


class TutorsStudents(Base):
    __tablename__ = "tutors_students"

    tutor_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete='CASCADE'),
        index=True
    )

    student_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("students.id", ondelete='CASCADE'),
        index=True
    )