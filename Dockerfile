
FROM python:3.12-slim

WORKDIR /app

COPY requirements-lock.txt .

RUN pip install --no-cache-dir -r requirements-lock.txt

COPY src/ ./src/
COPY data/ ./data/
COPY benchmarks/ ./benchmarks/

ENV PYTHONPATH=/app/src
ENV VOXGUARD_DB_PATH=/app/voxguard.db

CMD ["python", "-m", "voxguard.run", "--input", "data/sample_calls.json", "--db-path", "voxguard.db"]
