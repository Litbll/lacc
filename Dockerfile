# ==========================================
# Build Context: FastAPI Application
# ==========================================
FROM python:3.11-slim as builder

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Install required build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --user --no-cache-dir -r requirements.txt \
    && pip install --user --no-cache-dir gunicorn uvicorn

# ==========================================
# Run Context: Production Image
# ==========================================
FROM python:3.11-slim

WORKDIR /app

# Install runtime dependencies (e.g. mysql client libs)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    mariadb-client \
    && rm -rf /var/lib/apt/lists/*

# Copy installed python dependencies from the builder
COPY --from=builder /root/.local /root/.local

# Ensure local python binaries are on the PATH
ENV PATH=/root/.local/bin:$PATH

COPY . .

EXPOSE 8000

# Run the application through gunicorn
CMD ["gunicorn", "-c", "gunicorn_conf.py", "app.main:app"]
