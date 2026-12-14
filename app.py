import base64
from pathlib import Path

import cv2
import numpy as np
from flask import Flask, Response, jsonify, send_from_directory

from image_lab import EXAMPLES, PACKAGE_INFO, ROOT, run_example

SITE = ROOT / "image_lab"

app = Flask(__name__)


@app.get("/")
def index():
    return send_from_directory(SITE, "index.html")


@app.get("/styles.css")
def styles():
    return send_from_directory(SITE, "styles.css")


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
    path = ROOT / EXAMPLES[example_id]["asset"]
    image = cv2.imdecode(np.frombuffer(path.read_bytes(), dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        return jsonify({"error": "Could not decode the source image"}), 400
    ok, encoded = cv2.imencode(".png", image)
    if not ok:
        return jsonify({"error": "Could not encode the source image"}), 400
    return Response(encoded.tobytes(), mimetype="image/png")


@app.post("/api/run/<example_id>")
def run(example_id):
    if example_id not in EXAMPLES:
        return jsonify({"error": "Example not found"}), 404
    try:
        result = run_example(example_id)
        ok, encoded = cv2.imencode(".png", result)
        if not ok:
            raise RuntimeError("Could not encode the processed image")
        return jsonify({"image": base64.b64encode(encoded).decode("ascii")})
    except (cv2.error, OSError, RuntimeError, ValueError) as error:
        return jsonify({"error": str(error)}), 400
