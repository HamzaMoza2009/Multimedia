from __future__ import annotations

import base64
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import cv2
import imutils
import numpy as np

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "image_lab"

PACKAGE_INFO = {
    "opencv-python": {
        "name": "opencv-python",
        "import": "cv2",
        "description": "Read, transform, and display images.",
    },
    "imutils": {
        "name": "imutils",
        "import": "imutils",
        "description": "Convenience helpers for image transformations.",
    },
}

EXAMPLES: dict[str, dict[str, Any]] = {
    "bgr": {
        "number": "01",
        "title": "BGR channels",
        "category": "COLOR",
        "description": "View the BGR channel values using the image-processing code from your project.",
        "concept": "This lesson displays the BGR.py source exactly as it is saved in your project.",
        "asset": "BGR/image.jpg",
        "source_file": "BGR/BGR.py",
        "packages": ["opencv-python"],
        "operation": "channels",
    },
    "median": {
        "number": "02",
        "title": "Median blur",
        "category": "FILTER",
        "description": "Reduce salt-and-pepper noise while keeping strong edges relatively clear.",
        "concept": "The kernel size must be an odd number. A larger kernel removes more noise but can soften detail.",
        "asset": "Median/image.jpg",
        "source_file": "Median/Median.py",
        "packages": ["opencv-python"],
        "operation": "median",
    },
    "rotate": {
        "number": "03",
        "title": "Rotate",
        "category": "TRANSFORM",
        "description": "Turn the image by 180 degrees around its center.",
        "concept": "Rotation changes pixel positions. This example uses imutils.rotate with an angle in degrees.",
        "asset": "Rotate/image.jpg",
        "source_file": "Rotate/rotate_image.py",
        "packages": ["opencv-python", "imutils"],
        "operation": "rotate",
    },
    "resize": {
        "number": "04",
        "title": "Resize",
        "category": "TRANSFORM",
        "description": "Resize the image to a new width and height.",
        "concept": "cv2.resize expects the target size as (width, height). Change these values to control the output dimensions.",
        "asset": "Resize/image.jpg",
        "source_file": "Resize/Resize.py",
        "packages": ["opencv-python", "imutils"],
        "operation": "resize",
    },
    "translate": {
        "number": "05",
        "title": "Move on X / Y",
        "category": "TRANSFORM",
        "description": "Shift the image right and down without rotating it.",
        "concept": "Positive X moves right; negative X moves left. Positive Y moves down; negative Y moves up. Values are pixels.",
        "asset": "أي حاجه/image.jpg",
        "source_file": "أي حاجه/X_Y-axis.py",
        "packages": ["opencv-python", "imutils"],
        "operation": "translate",
    },
    "brightness": {
        "number": "06",
        "title": "Brightness",
        "category": "COLOR",
        "description": "Brighten the image by adding a constant value to its pixels.",
        "concept": "alpha controls contrast and beta controls brightness. Increase beta to brighten; lower it to darken.",
        "asset": "M/image.jpg",
        "source_file": "M/bright_image.py",
        "packages": ["opencv-python"],
        "operation": "brightness",
    },
}


def load_image(example_id: str, grayscale: bool = False):
    example = EXAMPLES[example_id]
    path = ROOT / example["asset"]
    mode = cv2.IMREAD_GRAYSCALE if grayscale else cv2.IMREAD_COLOR
    image_data = np.frombuffer(path.read_bytes(), dtype=np.uint8)
    image = cv2.imdecode(image_data, mode)
    if image is None:
        raise FileNotFoundError(f"Could not read example image: {path}")
    return image


def run_example(example_id: str):
    operation = EXAMPLES[example_id]["operation"]
    if operation == "channels":
        image = load_image(example_id, grayscale=True)
        result = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        result[:, :, 0] = 0
        result[:, :, 1] = 0
        return result
    image = load_image(example_id)
    if operation == "median":
        return cv2.medianBlur(image, ksize=7)
    if operation == "rotate":
        return imutils.rotate(image, 180)
    if operation == "resize":
        return imutils.resize(image, 100, 200)
    if operation == "translate":
        return imutils.translate(image, x=30, y=20)
    if operation == "brightness":
        return cv2.convertScaleAbs(image, alpha=1, beta=100)
    raise ValueError(f"Unknown example: {example_id}")


class ImageLabHandler(BaseHTTPRequestHandler):
    def send_bytes(self, body: bytes, content_type: str, status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, payload: Any, status: int = 200) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_bytes(body, "application/json; charset=utf-8", status)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        static_files = {
            "/": (SITE / "index.html", "text/html; charset=utf-8"),
            "/styles.css": (SITE / "styles.css", "text/css; charset=utf-8"),
            "/app.js": (SITE / "app.js", "text/javascript; charset=utf-8"),
        }
        if path in static_files:
            file_path, content_type = static_files[path]
            self.send_bytes(file_path.read_bytes(), content_type)
            return
        if path == "/api/examples":
            self.send_json([
                {
                    "id": example_id,
                    **{
                        key: value
                        for key, value in example.items()
                        if key not in {"source_file", "packages"}
                    },
                    "packages": [PACKAGE_INFO[name] for name in example["packages"]],
                    "code": (ROOT / example["source_file"]).read_text(encoding="utf-8"),
                }
                for example_id, example in EXAMPLES.items()
            ])
            return
        if path.startswith("/api/source/"):
            example_id = path.removeprefix("/api/source/")
            if example_id not in EXAMPLES:
                self.send_json({"error": "Example not found"}, 404)
                return
            image_path = ROOT / EXAMPLES[example_id]["asset"]
            image_data = np.frombuffer(image_path.read_bytes(), dtype=np.uint8)
            image = cv2.imdecode(image_data, cv2.IMREAD_COLOR)
            if image is None:
                self.send_json({"error": "Could not decode the source image"}, 400)
                return
            success, encoded = cv2.imencode(".png", image)
            if not success:
                self.send_json({"error": "Could not encode the source image"}, 400)
                return
            self.send_bytes(encoded.tobytes(), "image/png")
            return
        self.send_json({"error": "Not found"}, 404)

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        if not path.startswith("/api/run/"):
            self.send_json({"error": "Not found"}, 404)
            return
        example_id = path.removeprefix("/api/run/")
        if example_id not in EXAMPLES:
            self.send_json({"error": "Example not found"}, 404)
            return
        try:
            result = run_example(example_id)
            success, encoded = cv2.imencode(".png", result)
            if not success:
                raise RuntimeError("Could not encode the processed image")
            self.send_json({"image": base64.b64encode(encoded).decode("ascii")})
        except (cv2.error, OSError, RuntimeError, ValueError) as error:
            self.send_json({"error": str(error)}, 400)

    def log_message(self, format_string: str, *args: Any) -> None:
        print(f"{self.address_string()} - {format_string % args}")


def main() -> None:
    server = None
    for port in range(8000, 8011):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", port), ImageLabHandler)
            break
        except OSError:
            continue
    if server is None:
        raise RuntimeError("Could not find an available port between 8000 and 8010")

    print(f"OpenCV Learning Lab: http://127.0.0.1:{server.server_port}")
    print("Press Ctrl+C in this terminal to stop the server.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping the learning lab.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
