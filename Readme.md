# Patient Consultation Transcriber

A lightweight, self-hosted web application for recording and transcribing patient consultations **100% locally** using [`faster-whisper`](https://github.com/SYSTRAN/faster-whisper) inside Docker.

Audio is processed entirely on your own hardware and immediately deleted from disk after transcription. No audio or transcript data is sent to third-party cloud APIs.

---

## Features

- **100% Local Processing:** Powered by `faster-whisper` (CPU-optimized with `int8` quantization by default).
- **Automatic Audio Deletion:** Temporary audio files are removed from the server immediately after transcription completes.
- **Built-in HTTPS:** Generates a self-signed TLS certificate inside the container so browsers allow microphone access (`navigator.mediaDevices.getUserMedia`) over your local network.
- **Browser Recording & File Upload:** Record live consultations directly from your browser or upload existing `.m4a`, `.mp3`, `.wav`, `.webm`, or `.ogg` files.
- **Multi-Language Support:** Supports auto-detection or explicit language selection (English, French, Arabic, Spanish, Hindi, Punjabi, Chinese).
- **Timestamped Output:** View both the full transcript and individual timestamped segments, with one-click copy and `.txt` export.

---

## Prerequisites

- Docker & Docker Compose
- A modern web browser (Chrome, Edge, Firefox, or Safari)

---

## Quick Start

1. **Clone the repository:**
   ```bash
   git clone https://github.com/YOUR_USERNAME/patient-transcriber.git
   cd patient-transcriber
   ```

2. **Start the container:**
   ```bash
   docker compose up -d --build
   ```

   On first launch, the configured Whisper model (`small` by default, ~460 MB) will download into `./whisper-cache/`. Subsequent restarts load directly from cache.

3. **Open the web UI:**
   Navigate to `https://<server-ip>:8866` in your browser.

   > **Note on the self-signed certificate:** Because the container generates a self-signed TLS certificate for LAN microphone access, your browser will display a security warning the first time you visit. Click **Advanced → Proceed** to continue. For production or multi-device clinics, place this container behind a reverse proxy (e.g., Caddy or Nginx Proxy Manager) with a trusted certificate.

---

## Configuration

Customize settings in `docker-compose.yml` under `environment:`:

| Variable | Default | Description |
| :--- | :--- | :--- |
| `WHISPER_MODEL` | `small` | Model size: `tiny`, `base`, `small`, `medium`, `large-v3-turbo` |
| `WHISPER_DEVICE` | `cpu` | Inference device (`cpu` or `cuda`) |
| `WHISPER_COMPUTE_TYPE` | `int8` | Precision/quantization (`int8`, `float16`, `float32`) |

### Changing the Host Port

By default, host port `8866` is mapped to container port `5000`. Edit the `ports:` section in `docker-compose.yml` if you need a different port:

```yaml
ports:
  - "8866:5000"
```

---

## Project Structure

```text
patient-transcriber/
├── app.py               # Flask backend & faster-whisper transcription endpoint
├── docker-compose.yml   # Container orchestration & model cache volume
├── Dockerfile           # Python environment, ffmpeg, OpenSSL self-signed cert
├── templates/
│   └── index.html       # Single-page recording & transcription UI
├── .gitignore
└── README.md
```

---

## Privacy & Compliance Disclaimer

This project is provided as an open-source **reference implementation**. It is **not** a certified medical device and does **not** guarantee compliance with healthcare privacy regulations (such as HIPAA, PHIPA, or GDPR) out of the box.

Before using this tool in a clinical environment:
- Obtain patient consent before recording any consultation.
- Restrict access to your trusted local network (do **not** expose port `8866` directly to the public internet).
- Add authentication, audit logging, and trusted TLS certificates as required by your local regulatory framework.

---

## License

This project is licensed under the MIT License—see the `LICENSE` file for details.