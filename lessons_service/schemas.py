import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, model_validator


class LessonIn(BaseModel):
    start_time: datetime
    end_time: datetime

    @model_validator(mode="after")
    def check_times(self):
        if self.end_time <= self.start_time:
            raise ValueError("end_time должен быть позже start_time")
        return self


class LessonOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    tutor_id: uuid.UUID
    start_time: datetime
    end_time: datetime


class LessonStudentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    contacts: str | None = None


class AssignStudents(BaseModel):
    student_ids: list[uuid.UUID]


class PaidIn(BaseModel):
    paid: bool = True


class UnpaidOut(BaseModel):
    lesson_id: uuid.UUID
    start_time: datetime
    student_id: uuid.UUID
    student_name: str
