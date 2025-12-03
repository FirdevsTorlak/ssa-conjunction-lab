FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Reuse the same application code as the API
COPY backend/app ./app
COPY worker/worker_main.py ./worker_main.py

ENV DB_DSN=postgresql+psycopg2://ssa:ssa@db:5432/ssa_lab

CMD ["python", "worker_main.py"]
