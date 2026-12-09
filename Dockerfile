FROM python:3.14-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    curl \
    ripgrep \
    jq \
    procps \
    ca-certificates \
    libatomic1 \
    && rm -rf /var/lib/apt/lists/*

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN pip install --no-cache-dir playwright && playwright install --with-deps chromium

COPY . .

RUN mkdir -p /workspace
WORKDIR /workspace

ENV PYTHONUNBUFFERED=1

CMD ["python", "/app/maria.py"]