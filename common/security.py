import uuid
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from common.database import get_db
from common.models import User
from common.repo import RoleRepository, UserRepository
from common.settings import get_jwt_settings

TUTOR = "Tutor"
ASSISTANT = "Assistant"

bearer = HTTPBearer()


def create_access_token(user_id: uuid.UUID) -> str:
    settings = get_jwt_settings()
    expires = datetime.now(timezone.utc) + timedelta(minutes=settings.EXPIRE_MINUTES)
    return jwt.encode({"sub": str(user_id), "exp": expires},
                      settings.SECRET, algorithm=settings.ALGORITHM)


def get_user_role(user: User, db: Session) -> str:
    return RoleRepository(db).get_by_id(user.role_id).title


def get_current_user(creds: HTTPAuthorizationCredentials = Depends(bearer),
                     db: Session = Depends(get_db)) -> User:
    settings = get_jwt_settings()
    try:
        payload = jwt.decode(creds.credentials, settings.SECRET,
                             algorithms=[settings.ALGORITHM])
        user = UserRepository(db).get_by_id(uuid.UUID(payload["sub"]))
    except (jwt.PyJWTError, KeyError, ValueError):
        user = None
    if user is None:
        raise HTTPException(401, "Неверный или просроченный токен")
    return user


def get_tutor(user: User = Depends(get_current_user),
              db: Session = Depends(get_db)) -> User:
    if get_user_role(user, db) != TUTOR:
        raise HTTPException(403, "Доступно только репетитору")
    return user


def get_owner_id(user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)) -> uuid.UUID:
    if get_user_role(user, db) == TUTOR:
        return user.id
    return UserRepository(db).get_tutor_id(user.id)
