import uuid
from datetime import datetime, timedelta, timezone, tzinfo
from typing import Iterable, Sequence

from sqlalchemy import delete, select, update, inspect
from sqlalchemy.orm import Session

from common.models import Lesson, LessonsStudents, Student

from common.models.user import User
class LessonRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> Sequence[Lesson]:
        return self.db.scalars(select(Lesson)).all()

    def get_by_id(self, lesson_id: uuid.UUID) -> Lesson | None:
        return self.db.get(Lesson, lesson_id)

    def add(self, lesson: Lesson) -> Lesson:
        self.db.add(lesson)
        self.db.flush()
        return lesson

    def update(self, lesson: Lesson, **fields) -> Lesson:
        for key, value in fields.items():
            setattr(lesson, key, value)
            #print(inspect(lesson).persistent)

        user = User(email="fd", password_hash="", role_id=uuid.uuid4())
        #print(inspect(user).transient)
        self.db.flush()
        #print(inspect(user).transient)
        return lesson

    def remove(self, lesson: Lesson) -> None:
        self.db.delete(lesson)
        self.db.flush()

    def get_for_tutor(self, tutor_id: uuid.UUID) -> Sequence[Lesson]:
        stmt = (
            select(Lesson)
            .where(Lesson.tutor_id == tutor_id)
            .order_by(Lesson.start_time)
        )
        return self.db.scalars(stmt).all()

    def get_schedule_in_range(self, tutor_id: uuid.UUID,
                              start: datetime, end: datetime) -> Sequence[Lesson]:
        """расписание с началом в промежутке от start до end"""
        stmt = (
            select(Lesson)
            .where(Lesson.tutor_id == tutor_id,
                   Lesson.start_time >= start,
                   Lesson.start_time < end)
            .order_by(Lesson.start_time)
        )
        return self.db.scalars(stmt).all()

    def get_schedule_today(self, tutor_id: uuid.UUID,
                           tz: tzinfo = timezone.utc) -> Sequence[Lesson]:
        """расписание на сегодня"""
        now = datetime.now(tz)
        day_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        return self.get_schedule_in_range(tutor_id, day_start, day_start + timedelta(days=1))

    def assign_students(self, lesson_id: uuid.UUID,
                        student_ids: Iterable[uuid.UUID]) -> None:
        """назначение учеников на занятие"""
        existing = set(self.db.scalars(
            select(LessonsStudents.student_id)
            .where(LessonsStudents.lesson_id == lesson_id)
        ))
        for student_id in student_ids:
            if student_id not in existing:
                self.db.add(LessonsStudents(lesson_id=lesson_id, student_id=student_id))
                existing.add(student_id)
        self.db.flush()

    def unassign_student(self, lesson_id: uuid.UUID, student_id: uuid.UUID) -> None:
        self.db.execute(
            delete(LessonsStudents).where(
                LessonsStudents.lesson_id == lesson_id,
                LessonsStudents.student_id == student_id,
            )
        )
        self.db.flush()

    def get_students(self, lesson_id: uuid.UUID) -> Sequence[Student]:
        stmt = (
            select(Student)
            .join(LessonsStudents, LessonsStudents.student_id == Student.id)
            .where(LessonsStudents.lesson_id == lesson_id)
            .order_by(Student.name)
        )
        return self.db.scalars(stmt).all()

    def get_student_lessons(self, student_id: uuid.UUID) -> Sequence[Lesson]:
        """все занятия ученика"""
        stmt = (
            select(Lesson)
            .join(LessonsStudents, LessonsStudents.lesson_id == Lesson.id)
            .where(LessonsStudents.student_id == student_id)
            .order_by(Lesson.start_time)
        )
        return self.db.scalars(stmt).all()

    def set_paid(self, lesson_id: uuid.UUID, student_id: uuid.UUID,
                 paid: bool = True) -> None:
        self.db.execute(
            update(LessonsStudents)
            .where(LessonsStudents.lesson_id == lesson_id,
                   LessonsStudents.student_id == student_id)
            .values(is_paid=paid)
        )
        self.db.flush()

    def get_unpaid(self, tutor_id: uuid.UUID):
        """неоплаченные занятия репетитора"""
        stmt = (
            select(Lesson, Student)
            .join(LessonsStudents, LessonsStudents.lesson_id == Lesson.id)
            .join(Student, Student.id == LessonsStudents.student_id)
            .where(Lesson.tutor_id == tutor_id,
                   LessonsStudents.is_paid.is_(False))
            .order_by(Lesson.start_time)
        )
        return self.db.execute(stmt).all()