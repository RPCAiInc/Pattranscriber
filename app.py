import os
import tempfile
from flask import Flask, render_template, request, jsonify
from faster_whisper import WhisperModel

app = Flask(__name__)

# Load model once at startup
MODEL_SIZE = os.getenv("WHISPER_MODEL", "small")
DEVICE = os.getenv("WHISPER_DEVICE", "cpu")
COMPUTE_TYPE = os.getenv("WHISPER_COMPUTE_TYPE", "int8")

print(f"Loading Whisper model '{MODEL_SIZE}' on {DEVICE} ({COMPUTE_TYPE})...")
model = WhisperModel(MODEL_SIZE, device=DEVICE, compute_type=COMPUTE_TYPE)
print("Model ready.")


@app.route("/")
def index():
    return render_template("index.html", model_size=MODEL_SIZE)


@app.route("/transcribe", methods=["POST"])
def transcribe():
    if "audio" not in request.files:
        return jsonify({"error": "No audio file provided"}), 400

    audio_file = request.files["audio"]
    if not audio_file.filename:
        return jsonify({"error": "Empty filename"}), 400

    language = request.form.get("language") or None
    suffix = os.path.splitext(audio_file.filename)[1] or ".webm"

    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            audio_file.save(tmp.name)
            temp_path = tmp.name

        segments, info = model.transcribe(
            temp_path,
            beam_size=5,
            vad_filter=True,
            language=language,
        )

        transcript_lines = []
        for segment in segments:
            start = f"{int(segment.start // 60):02d}:{int(segment.start % 60):02d}"
            transcript_lines.append({
                "timestamp": start,
                "text": segment.text.strip(),
            })

        full_text = " ".join(line["text"] for line in transcript_lines)

        return jsonify({
            "language": info.language,
            "duration": round(info.duration, 1),
            "full_text": full_text,
            "segments": transcript_lines,
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        # Immediately delete patient audio from disk after processing
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
