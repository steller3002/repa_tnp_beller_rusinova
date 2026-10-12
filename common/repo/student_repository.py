import uuid
from typing import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from common.models import Student, TutorsStudents


class StudentRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> Sequence[Student]:
        return self.db.scalars(select(Student)).all()

    def get_by_id(self, student_id: uuid.UUID) -> Student | None:
        return self.db.get(Student, student_id)

    def get_for_tutor(self, tutor_id: uuid.UUID) -> Sequence[Student]:
        """полные данные учеников репетитора (для роли Tutor)"""
        stmt = (
            select(Student)
            .join(TutorsStudents, TutorsStudents.student_id == Student.id)
            .where(TutorsStudents.tutor_id == tutor_id)
            .order_by(Student.name)
        )
        return self.db.scalars(stmt).all()

    def get_for_assistant(self, tutor_id: uuid.UUID):
        """только id, имя и контакты, без заметок и ставки (для роли Assistant)"""
        stmt = (
            select(Student.id, Student.name, Student.contacts)
            .join(TutorsStudents, TutorsStudents.student_id == Student.id)
            .where(TutorsStudents.tutor_id == tutor_id)
            .order_by(Student.name)
        )
        return self.db.execute(stmt).all()

    def belongs_to_tutor(self, student_id: uuid.UUID, tutor_id: uuid.UUID) -> bool:
        """проверка доступа: этот ученик принадлежит этому репетитору?"""
        stmt = select(TutorsStudents.id).where(
            TutorsStudents.student_id == student_id,
            TutorsStudents.tutor_id == tutor_id,
        )
        return self.db.scalar(stmt) is not None

    def create_for_tutor(self, tutor_id: uuid.UUID, **data) -> Student:
        """создаёт ученика и сразу привязывает его к репетитору"""
        student = Student(**data)
        self.db.add(student)
        self.db.flush()
        self.db.add(TutorsStudents(tutor_id=tutor_id, student_id=student.id))
        self.db.flush()
        return student

    def update(self, student: Student, **fields) -> Student:
        for key, value in fields.items():
            setattr(student, key, value)
        self.db.flush()
        return student

    def remove(self, student: Student) -> None:
        self.db.delete(student)
        self.db.flush()