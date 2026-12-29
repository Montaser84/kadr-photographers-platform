FROM python:3.12-slim

WORKDIR /app
COPY web-backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY web-backend/ .

EXPOSE 80

CMD ["sh", "-c", "uvicorn server:app --host 0.0.0.0 --port ${PORT:-80}"]
