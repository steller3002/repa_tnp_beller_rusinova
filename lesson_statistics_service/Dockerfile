FROM python:3.12-slim

WORKDIR /app

COPY lesson_statistics_service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY lesson_statistics_service ./lesson_statistics_service

CMD ["python", "-m", "lesson_statistics_service.main"]
