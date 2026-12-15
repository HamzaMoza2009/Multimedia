import base64
from pathlib import Path

import cv2
from flask import Flask, Response, jsonify, request, send_from_directory

from image_lab import EXAMPLES, PACKAGE_INFO, ROOT, run_example, source_image

SITE = ROOT / "image_lab"

app = Flask(__name__)


@app.get("/")
def index():
    return send_from_directory(SITE, "index.html")


@app.get("/styles.css")
def styles():
    return send_from_directory(SITE, "styles.css")


@app.get("/picker.css")
def picker_styles():
    return send_from_directory(SITE, "picker.css")


@app.get("/controls.css")
def control_styles():
    return send_from_directory(SITE, "controls.css")


@app.get("/app.js")
def app_js():
    return send_from_directory(SITE, "app.js")


@app.get("/api/examples")
def examples():
    return jsonify([
        {
            "id": example_id,
            **{k: v for k, v in example.items() if k not in {"source_file", "packages"}},
            "packages": [PACKAGE_INFO[name] for name in example["packages"]],
            "code": (ROOT / example["source_file"]).read_text(encoding="utf-8"),
        }
        for example_id, example in EXAMPLES.items()
    ])


@app.get("/api/source/<example_id>")
def source(example_id):
    if example_id not in EXAMPLES:
        return jsonify({"error": "Example not found"}), 404
    try:
        image = source_image(example_id)
    except (FileNotFoundError, KeyError):
        return jsonify({"error": "Could not decode the source image"}), 400
    ok, encoded = cv2.imencode(".png", image)
    if not ok:
        return jsonify({"error": "Could not encode the source image"}), 400
    return Response(encoded.tobytes(), mimetype="image/png")


@app.post("/api/run/<example_id>")
def run(example_id):
    if example_id not in EXAMPLES:
        return jsonify({"error": "Example not found"}), 404
    params = request.get_json(silent=True)
    if not isinstance(params, dict):
        params = {}
    try:
        result = run_example(example_id, params)
        if isinstance(result, dict):
            return jsonify({"text": result})
        ok, encoded = cv2.imencode(".png", result)
        if not ok:
            raise RuntimeError("Could not encode the processed image")
        return jsonify({"image": base64.b64encode(encoded).decode("ascii")})
    except (cv2.error, OSError, RuntimeError, ValueError) as error:
        return jsonify({"error": str(error)}), 400
