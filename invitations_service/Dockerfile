FROM python:3.12-slim

WORKDIR /app

COPY invitations_service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY common ./common
COPY invitations_service ./invitations_service

CMD ["uvicorn", "invitations_service.main:app", "--host", "0.0.0.0", "--port", "8000"]
