import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import DateTime, func, String, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from common.models.base import Base


INVITATION_TTL = timedelta(minutes=10)

def _expires() -> datetime:
    return datetime.now(timezone.utc) + INVITATION_TTL


class Invitation(Base):
    __tablename__ = "invitations"

    reference: Mapped[str] = mapped_column(String, unique=True, default=lambda: str(uuid.uuid4()))
    is_used: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now())
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_expires)

    tutor_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))