import os
import tempfile
from pathlib import Path
from flask import Flask, jsonify, render_template, request
from werkzeug.utils import secure_filename

from management import settings
from engine.model_loader import load_model
from engine.prompt_architect import create_prompt

BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024
ALLOWED = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
_model = None

@app.get("/")
def index():
    return render_template("index.html")

@app.get("/api/status")
def status():
    return jsonify({"model_loaded": _model is not None, "model_path": str(settings.MODEL_PATH)})

@app.post("/api/model/load")
def model_load():
    global _model
    if _model is not None:
        return jsonify({"ok": True, "message": "Model already loaded."})
    try:
        _model = load_model(settings)
        return jsonify({"ok": True, "message": "Qwen3-VL loaded and ready."})
    except Exception as exc:
        return jsonify({"ok": False, "error": f"{type(exc).__name__}: {exc}"}), 500

@app.post("/api/model/unload")
def model_unload():
    global _model
    _model = None
    try:
        import gc
        gc.collect()
    except Exception:
        pass
    return jsonify({"ok": True, "message": "Model unloaded."})

@app.post("/api/generate")
def generate_prompt():
    if _model is None:
        return jsonify({"ok": False, "error": "Load the local model first."}), 409
    prompt = request.form.get("prompt", "").strip()
    try:
        duration = int(request.form.get("duration", "6"))
    except ValueError:
        return jsonify({"ok": False, "error": "Duration must be an integer."}), 400
    if not prompt:
        return jsonify({"ok": False, "error": "Enter a video idea first."}), 400
    if duration < 1 or duration > 86400:
        return jsonify({"ok": False, "error": "Duration must be between 1 and 86400 seconds."}), 400

    image = request.files.get("image")
    temp_path = None
    if image and image.filename:
        suffix = Path(secure_filename(image.filename)).suffix.lower()
        if suffix not in ALLOWED:
            return jsonify({"ok": False, "error": "Unsupported image type."}), 400
        fd, temp_path = tempfile.mkstemp(prefix="ltx_prompt_", suffix=suffix)
        os.close(fd)
        image.save(temp_path)

    options = {key: request.form.get(key, default) for key, default in {
        "style": "Natural cinematic", "mood": "As appropriate to prompt",
        "camera": "Motivated camera movement", "lighting": "Cinematic natural lighting",
        "audio": "Natural synchronized audio", "quality": "High detail"
    }.items()}
    try:
        result = create_prompt(_model, prompt, duration, temp_path, options)
        return jsonify({"ok": True, "result": {
            "scene": result["scene"], "timeline": result["timeline"],
            "negative": result["negative"]
        }})
    except Exception as exc:
        return jsonify({"ok": False, "error": f"{type(exc).__name__}: {exc}"}), 500
    finally:
        if temp_path:
            try: os.remove(temp_path)
            except OSError: pass

@app.errorhandler(413)
def too_large(_error):
    return jsonify({"ok": False, "error": "Image exceeds the 20 MB upload limit."}), 413

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=7860, debug=False, threaded=True)
