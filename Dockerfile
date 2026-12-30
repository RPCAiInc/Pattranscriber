FROM python:3.11-slim

WORKDIR /app

# Install ffmpeg (required by faster-whisper for audio decoding) and openssl (for HTTPS cert)
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    openssl \
    && rm -rf /var/lib/apt/lists/*

# Install Flask, Gunicorn, faster-whisper, and requests
RUN pip install --no-cache-dir \
    flask==3.1.0 \
    gunicorn==23.0.0 \
    faster-whisper==1.1.1 \
    requests==2.32.3

# Generate a self-signed TLS certificate for LAN HTTPS microphone access
RUN mkdir -p /app/certs && \
    openssl req -x509 -newkey rsa:4096 -nodes \
    -out /app/certs/cert.pem \
    -keyout /app/certs/key.pem \
    -days 3650 \
    -subj "/CN=patient-transcriber.local"

COPY app.py .
COPY templates/ ./templates/

EXPOSE 5000

# Single worker with threads avoids loading multiple copies of the Whisper model into RAM
# Serving over HTTPS so browsers allow microphone recording on LAN IPs
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--certfile", "/app/certs/cert.pem", "--keyfile", "/app/certs/key.pem", "--workers", "1", "--threads", "4", "--timeout", "300", "app:app"]
