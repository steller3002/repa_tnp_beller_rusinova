from fastapi import FastAPI

from auth_service.routes import router
from common.database import SessionLocal, engine
from common.models import Base, Roles
from common.repo import RoleRepository
from common.security import ASSISTANT, TUTOR

Base.metadata.create_all(engine)

with SessionLocal() as db:
    repo = RoleRepository(db)
    for title in (TUTOR, ASSISTANT):
        if repo.get_by_title(title) is None:
            repo.add(Roles(title=title))
    db.commit()

app = FastAPI()
app.include_router(router)
