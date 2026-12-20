import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from common.database import get_db
from common.models import Lesson, User
from common.repo import LessonRepository, StudentRepository
from common.security import get_owner_id, get_tutor
from lessons_service.schemas import (AssignStudents, LessonIn, LessonOut,
                                     LessonStudentOut, PaidIn, UnpaidOut)

router = APIRouter(prefix="/lessons")


def get_own_lesson(lesson_id: uuid.UUID, owner_id: uuid.UUID, db: Session) -> Lesson:
    lesson = LessonRepository(db).get_by_id(lesson_id)
    if lesson is None or lesson.tutor_id != owner_id:
        raise HTTPException(404, "Занятие не найдено")
    return lesson


@router.get("", response_model=list[LessonOut])
def list_lessons(owner_id: uuid.UUID = Depends(get_owner_id),
                 db: Session = Depends(get_db)):
    return LessonRepository(db).get_for_tutor(owner_id)


@router.get("/today", response_model=list[LessonOut])
def lessons_today(owner_id: uuid.UUID = Depends(get_owner_id),
                  db: Session = Depends(get_db)):
    return LessonRepository(db).get_schedule_today(owner_id)


@router.get("/unpaid", response_model=list[UnpaidOut])
def unpaid(tutor: User = Depends(get_tutor), db: Session = Depends(get_db)):
    rows = LessonRepository(db).get_unpaid(tutor.id)
    return [UnpaidOut(lesson_id=lesson.id, start_time=lesson.start_time,
                      student_id=student.id, student_name=student.name)
            for lesson, student in rows]


@router.post("", response_model=LessonOut, status_code=201)
def create_lesson(data: LessonIn, tutor: User = Depends(get_tutor),
                  db: Session = Depends(get_db)):
    lesson = LessonRepository(db).add(Lesson(tutor_id=tutor.id, **data.model_dump()))
    db.commit()
    return lesson


@router.get("/{lesson_id}", response_model=LessonOut)
def get_lesson(lesson_id: uuid.UUID, owner_id: uuid.UUID = Depends(get_owner_id),
               db: Session = Depends(get_db)):
    return get_own_lesson(lesson_id, owner_id, db)


@router.put("/{lesson_id}", response_model=LessonOut)
def update_lesson(lesson_id: uuid.UUID, data: LessonIn,
                  tutor: User = Depends(get_tutor), db: Session = Depends(get_db)):
    lesson = get_own_lesson(lesson_id, tutor.id, db)
    LessonRepository(db).update(lesson, **data.model_dump())
    db.commit()
    return lesson


@router.delete("/{lesson_id}", status_code=204)
def delete_lesson(lesson_id: uuid.UUID, tutor: User = Depends(get_tutor),
                  db: Session = Depends(get_db)):
    lesson = get_own_lesson(lesson_id, tutor.id, db)
    LessonRepository(db).remove(lesson)
    db.commit()


@router.get("/{lesson_id}/students", response_model=list[LessonStudentOut])
def lesson_students(lesson_id: uuid.UUID, owner_id: uuid.UUID = Depends(get_owner_id),
                    db: Session = Depends(get_db)):
    get_own_lesson(lesson_id, owner_id, db)
    return LessonRepository(db).get_students(lesson_id)


@router.post("/{lesson_id}/students", status_code=204)
def assign_students(lesson_id: uuid.UUID, data: AssignStudents,
                    tutor: User = Depends(get_tutor), db: Session = Depends(get_db)):
    get_own_lesson(lesson_id, tutor.id, db)
    students = StudentRepository(db)
    for student_id in data.student_ids:
        if not students.belongs_to_tutor(student_id, tutor.id):
            raise HTTPException(404, f"Ученик {student_id} не найден")
    LessonRepository(db).assign_students(lesson_id, data.student_ids)
    db.commit()


@router.delete("/{lesson_id}/students/{student_id}", status_code=204)
def unassign_student(lesson_id: uuid.UUID, student_id: uuid.UUID,
                     tutor: User = Depends(get_tutor), db: Session = Depends(get_db)):
    get_own_lesson(lesson_id, tutor.id, db)
    LessonRepository(db).unassign_student(lesson_id, student_id)
    db.commit()


@router.put("/{lesson_id}/students/{student_id}/paid", status_code=204)
def set_paid(lesson_id: uuid.UUID, student_id: uuid.UUID, data: PaidIn,
             tutor: User = Depends(get_tutor), db: Session = Depends(get_db)):
    get_own_lesson(lesson_id, tutor.id, db)
    LessonRepository(db).set_paid(lesson_id, student_id, data.paid)
    db.commit()
