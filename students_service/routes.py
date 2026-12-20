import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from common.database import get_db
from common.models import Student, User
from common.repo import StudentRepository
from common.security import TUTOR, get_current_user, get_owner_id, get_tutor, get_user_role
from students_service.schemas import StudentIn, StudentOut

router = APIRouter(prefix="/students")


def get_own_student(student_id: uuid.UUID, tutor: User, db: Session) -> Student | None:
    repo = StudentRepository(db)
    if not repo.belongs_to_tutor(student_id, tutor.id):
        raise HTTPException(404, "Ученик не найден")
    return repo.get_by_id(student_id)


@router.get("", response_model=list[StudentOut])
def list_students(user: User = Depends(get_current_user),
                  owner_id: uuid.UUID = Depends(get_owner_id),
                  db: Session = Depends(get_db)):
    repo = StudentRepository(db)
    if get_user_role(user, db) == TUTOR:
        return repo.get_for_tutor(owner_id)
    return [StudentOut(id=r.id, name=r.name, contacts=r.contacts)
            for r in repo.get_for_assistant(owner_id)]


@router.post("", response_model=StudentOut, status_code=201)
def create_student(data: StudentIn, tutor: User = Depends(get_tutor),
                   db: Session = Depends(get_db)):
    student = StudentRepository(db).create_for_tutor(tutor.id, **data.model_dump())
    db.commit()
    return student


@router.get("/{student_id}", response_model=StudentOut)
def get_student(student_id: uuid.UUID, tutor: User = Depends(get_tutor),
                db: Session = Depends(get_db)):
    return get_own_student(student_id, tutor, db)


@router.put("/{student_id}", response_model=StudentOut)
def update_student(student_id: uuid.UUID, data: StudentIn,
                   tutor: User = Depends(get_tutor), db: Session = Depends(get_db)):
    student = get_own_student(student_id, tutor, db)
    StudentRepository(db).update(student, **data.model_dump())
    db.commit()
    return student


@router.delete("/{student_id}", status_code=204)
def delete_student(student_id: uuid.UUID, tutor: User = Depends(get_tutor),
                   db: Session = Depends(get_db)):
    student = get_own_student(student_id, tutor, db)
    StudentRepository(db).remove(student)
    db.commit()
