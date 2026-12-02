FROM python:3.10-slim

WORKDIR /app

# Install system dependencies for OpenCV, PostgreSQL client, and build tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    python3-dev \
    libpq-dev \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip, setuptools, and wheel to ensure pre-built wheels are used
RUN pip install --no-cache-dir --upgrade pip setuptools wheel

# Install python dependencies preferring pre-compiled binary wheels
COPY requirements.txt .
RUN pip install --no-cache-dir --prefer-binary -r requirements.txt

# Copy application code
COPY . .

# Expose FastAPI port
EXPOSE 8000

CMD ["sh", "-c", "alembic upgrade head && exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
