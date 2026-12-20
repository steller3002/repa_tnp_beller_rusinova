from fastapi import FastAPI

from students_service.routes import router

app = FastAPI()
app.include_router(router)
