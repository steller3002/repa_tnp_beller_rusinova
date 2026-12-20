import uuid

from pydantic import BaseModel, ConfigDict


class StudentIn(BaseModel):
    name: str
    contacts: str | None = None
    info: str | None = None
    rate: int


class StudentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    contacts: str | None = None
    info: str | None = None
    rate: int | None = None
