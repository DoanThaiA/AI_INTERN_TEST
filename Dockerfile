FROM python:3.10 AS builder

WORKDIR /app

RUN apt-get update && apt-get install -y build-essential \
    && pip install --upgrade pip

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt -t /app/packages

FROM python:3.10-slim

WORKDIR /app

COPY --from=builder /app/packages /usr/local/lib/python3.10/site-packages
COPY . .

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
