from fastapi import FastAPI

from lessons_service.routes import router

app = FastAPI()
app.include_router(router)
