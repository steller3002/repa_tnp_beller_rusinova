import os
import uuid

import grpc

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from common.database import get_db
from common.models import Lesson, User
from common.repo import LessonRepository, StudentRepository
from common.security import get_owner_id, get_tutor
from lessons_service.events import publish_event
from lesson_statistics_service import statistics_pb2, statistics_pb2_grpc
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


@router.get("/statistics")
def lesson_statistics(owner_id: uuid.UUID = Depends(get_owner_id),
                      db: Session = Depends(get_db)):
    print("[API] Получен запрос статистики")
    lessons = LessonRepository(db).get_for_tutor(owner_id)
    requests = []
    for lesson in lessons:
        m = (lesson.end_time - lesson.start_time).total_seconds() / 60
        requests.append(statistics_pb2.StatisticsRequest(minutes=m))

    address = os.getenv("STATISTICS_GRPC_ADDRESS", "localhost:50051")
    print("[API] Отправляем длительности занятий в gRPC")
    try:
        with grpc.insecure_channel(address) as channel:
            client = statistics_pb2_grpc.LessonStatisticsStub(channel)
            result = client.Calculate(iter(requests), timeout=5)
    except grpc.RpcError as e:
        if e.code() == grpc.StatusCode.DEADLINE_EXCEEDED:
            raise HTTPException(503, "Истек таймаут ожидания ответа от сервера")
        if e.code() == grpc.StatusCode.UNIMPLEMENTED:
            raise HTTPException(503, "Метод не реализован или не поддерживается сервером")
        raise HTTPException(503, "Сервис статистики недоступен")

    print("[API] Получен ответ gRPC, возвращаем пользователю")
    return {"lesson_count": result.lesson_count,
            "total_minutes": result.total_minutes,
            "average_minutes": result.average_minutes}


@router.post("", response_model=LessonOut, status_code=201)
def create_lesson(data: LessonIn, tutor: User = Depends(get_tutor),
                  db: Session = Depends(get_db)):
    print("[API] Получен запрос на создание занятия")
    lesson = LessonRepository(db).add(Lesson(tutor_id=tutor.id, **data.model_dump()))
    db.commit()
    print(f"[API] Занятие {lesson.id} сохранено в БД")
    publish_event({"event": "lesson_created",
                   "lesson_id": str(lesson.id),
                   "tutor_id": str(tutor.id),
                   "start_time": lesson.start_time.isoformat()})
    print("[API] Возвращаем ответ пользователю")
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
    print("[API] Получен запрос на удаление занятия")
    lesson = get_own_lesson(lesson_id, tutor.id, db)
    start_time = lesson.start_time
    LessonRepository(db).remove(lesson)
    db.commit()
    print(f"[API] Занятие {lesson_id} удалено из БД")
    publish_event({"event": "lesson_deleted",
                   "lesson_id": str(lesson_id),
                   "tutor_id": str(tutor.id),
                   "start_time": start_time.isoformat()})
    print("[API] Возвращаем ответ пользователю")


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
    print("[API] Получен запрос на изменение оплаты")
    get_own_lesson(lesson_id, tutor.id, db)
    LessonRepository(db).set_paid(lesson_id, student_id, data.paid)
    db.commit()
    print("[API] Статус оплаты сохранён в БД")
    publish_event({"event": "lesson_paid",
                   "lesson_id": str(lesson_id),
                   "student_id": str(student_id),
                   "tutor_id": str(tutor.id),
                   "paid": data.paid})
    print("[API] Возвращаем ответ пользователю")
