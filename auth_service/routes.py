from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from auth_service.schemas import Credentials, TokenOut, UserOut
from common.database import get_db
from common.models import User
from common.passwords import hash_password, verify_password
from common.repo import RoleRepository, UserRepository
from common.security import TUTOR, create_access_token, get_current_user, get_user_role

router = APIRouter(prefix="/auth")


@router.post("/register", response_model=UserOut, status_code=201)
def register(data: Credentials, db: Session = Depends(get_db)):
    users = UserRepository(db)
    if users.get_by_email(data.email):
        raise HTTPException(409, "Email уже занят")
    role = RoleRepository(db).get_by_title(TUTOR)
    user = users.add(User(email=data.email, password_hash=hash_password(data.password),
                          role_id=role.id))
    db.commit()
    return UserOut(id=user.id, email=user.email, role=TUTOR)


@router.post("/login", response_model=TokenOut)
def login(data: Credentials, db: Session = Depends(get_db)):
    user = UserRepository(db).get_by_email(data.email)
    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Неверный email или пароль")
    return TokenOut(access_token=create_access_token(user.id))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return UserOut(id=user.id, email=user.email, role=get_user_role(user, db))
