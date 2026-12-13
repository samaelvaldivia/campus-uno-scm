FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt requirements-postgres.txt ./
RUN pip install --no-cache-dir -r requirements-postgres.txt && useradd -u 10001 -m campus
COPY api api
COPY db db
COPY web web
COPY ops ops
COPY campus.py VERSION ./
USER 10001
CMD ["sh","-c","python -m ops.migrate && exec uvicorn api.main:app --host 0.0.0.0 --port 8000"]
