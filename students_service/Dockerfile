FROM python:3.12-slim

WORKDIR /app

COPY students_service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY common ./common
COPY students_service ./students_service

CMD ["uvicorn", "students_service.main:app", "--host", "0.0.0.0", "--port", "8000"]
