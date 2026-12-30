
# ==========================================
# StoreFlow - Production Dockerfile
# ==========================================

FROM python:3.12-slim

# Python environment
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Working directory
WORKDIR /app

# Install dependencies
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY app/ ./app/
COPY alembic.ini ./alembic.ini
COPY alembic/ ./alembic/

# Create non-root user and prepare writable directory
# Create non-root user and prepare writable directory
RUN useradd --create-home appuser \
    && mkdir -p /app/data && chown -R appuser:appuser /app

USER appuser
# Run application as non-root
USER appuser

# Application port
EXPOSE 8000

# Healthcheck
HEALTHCHECK --interval=30s \
    --timeout=3s \
    --start-period=10s \
    --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health', timeout=2)"]

# Run database migrations and start FastAPI
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
 
