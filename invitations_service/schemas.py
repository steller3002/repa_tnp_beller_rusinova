import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr


class InvitationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    reference: str
    is_used: bool
    expires_at: datetime


class Credentials(BaseModel):
    email: EmailStr
    password: str


class AssistantOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
