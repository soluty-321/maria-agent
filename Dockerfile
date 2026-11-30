FROM python:3.14-slim

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p /workspace
WORKDIR /workspace

ENV PYTHONUNBUFFERED=1

CMD ["python", "/app/maria.py"]