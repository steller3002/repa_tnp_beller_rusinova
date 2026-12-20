FROM python:3.12-slim

WORKDIR /app

COPY lessons_service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY common ./common
COPY lessons_service ./lessons_service
COPY lesson_statistics_service ./lesson_statistics_service

CMD ["uvicorn", "lessons_service.main:app", "--host", "0.0.0.0", "--port", "8000"]
