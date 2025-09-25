FROM python:3.11-slim

WORKDIR /app

# Install system deps for MySQL client
RUN apt-get update && apt-get install -y --no-install-recommends \
    libmariadb-dev libmariadb-dev-compat gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# Install Python dependencies
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir fastapi uvicorn jinja2 python-multipart

COPY . .

EXPOSE 8080

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"]

