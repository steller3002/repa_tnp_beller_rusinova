from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from common.database import get_db
from common.models import User
from common.passwords import hash_password
from common.repo import InvitationRepository, RoleRepository, UserRepository
from common.security import ASSISTANT, get_tutor
from invitations_service.schemas import AssistantOut, Credentials, InvitationOut

router = APIRouter()


@router.post("/invitations", response_model=InvitationOut, status_code=201)
def create_invitation(tutor: User = Depends(get_tutor), db: Session = Depends(get_db)):
    invitation = InvitationRepository(db).create_for_tutor(tutor.id)
    db.commit()
    return invitation


@router.get("/invitations", response_model=list[InvitationOut])
def list_invitations(tutor: User = Depends(get_tutor), db: Session = Depends(get_db)):
    return InvitationRepository(db).get_for_tutor(tutor.id)


@router.post("/invitations/{reference}/accept", response_model=AssistantOut, status_code=201)
def accept_invitation(reference: str, data: Credentials, db: Session = Depends(get_db)):
    if UserRepository(db).get_by_email(data.email):
        raise HTTPException(409, "Email уже занят")
    role = RoleRepository(db).get_by_title(ASSISTANT)
    try:
        user = InvitationRepository(db).accept(
            reference, data.email, hash_password(data.password), role.id)
    except ValueError as e:
        raise HTTPException(400, str(e))
    db.commit()
    return user


@router.get("/invitations/assistants", response_model=list[AssistantOut])
def list_assistants(tutor: User = Depends(get_tutor), db: Session = Depends(get_db)):
    return UserRepository(db).get_assistants(tutor.id)
