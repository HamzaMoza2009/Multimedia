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
        "run_note": "The slider sets the angle for the live run. The example code keeps 180\u00b0.",
        "control": {
            "name": "angle",
            "label": "ANGLE",
            "min": 0,
            "max": 360,
            "step": 15,
            "default": 180,
            "unit": "\u00b0",
        },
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
    "line": {
        "number": "07",
        "title": "Draw a line",
        "category": "DRAWING",
        "description": "Draw a straight line between two points on a blank canvas.",
        "concept": "cv2.line takes two points, a BGR color, and a thickness. Point (0, 0) is the top-left corner of the image.",
        "canvas": [500, 500],
        "source_file": "Drawing/line.py",
        "packages": ["opencv-python"],
        "operation": "line",
    },
    "circle": {
        "number": "08",
        "title": "Draw a circle",
        "category": "DRAWING",
        "description": "Draw a circle from a center point and a radius.",
        "concept": "cv2.circle takes the center, the radius, a BGR color, and a thickness. Use -1 as the thickness to fill the shape.",
        "canvas": [500, 500],
        "source_file": "Drawing/circle.py",
        "packages": ["opencv-python"],
        "operation": "circle",
    },
    "scale_factor": {
        "number": "09",
        "title": "Scale by factor",
        "category": "TRANSFORM",
        "description": "Scale a drawn shape by 1.5 in both directions with cv2.resize.",
        "concept": "Passing None as the size and giving fx and fy scales by a factor, so the output keeps the original proportions.",
        "canvas": [300, 300],
        "source_file": "Drawing/scale_factor.py",
        "packages": ["opencv-python"],
        "operation": "scale_factor",
    },
    "rotate_matrix": {
        "number": "10",
        "title": "Rotate with matrix",
        "category": "TRANSFORM",
        "description": "Rotate a drawn shape by 45 degrees around the center of the image.",
        "concept": "cv2.getRotationMatrix2D builds the transform and cv2.warpAffine applies it. Positive angles turn counter-clockwise.",
        "canvas": [300, 300],
        "source_file": "Drawing/rotate_matrix.py",
        "packages": ["opencv-python"],
        "operation": "rotate_matrix",
    },
    "clip_raw": {
        "number": "11",
        "title": "Clipping: raw lines",
        "category": "CLIPPING",
        "description": "Draw two lines over a clipping window without clipping them.",
        "concept": "The lines run past the green window. This is the starting point before any line clipping is applied.",
        "canvas": [400, 400],
        "source_file": "Clipping/clipping_raw.py",
        "packages": ["opencv-python"],
        "operation": "clip_raw",
    },
    "clip_window": {
        "number": "12",
        "title": "Clipping: Cohen-Sutherland",
        "short": "Clipping: window",
        "category": "CLIPPING",
        "description": "Clip the same two lines so they stay inside the window.",
        "concept": "Each endpoint is pulled back to the window edges (x_min, x_max, y_min, y_max) before the line is drawn.",
        "canvas": [400, 400],
        "source_file": "Clipping/clipping_window.py",
        "packages": ["opencv-python"],
        "operation": "clip_window",
    },
    "to_gray": {
        "number": "13",
        "title": "24-bit to 8-bit",
        "category": "COLOR",
        "description": "Convert a 24-bit color image to an 8-bit grayscale image.",
        "concept": "cv2.COLOR_BGR2GRAY drops the color channels and keeps one brightness value per pixel.",
        "asset": "Convert/image.jpg",
        "sample": "generated",
        "source_file": "Convert/to_gray.py",
        "packages": ["opencv-python"],
        "operation": "to_gray",
    },
    "hue": {
        "number": "14",
        "title": "HSV: hue shift",
        "category": "COLOR",
        "description": "Shift the hue channel to move every color around the color wheel.",
        "concept": "Hue runs from 0 to 179 in OpenCV, so the shift wraps with % 180 before the image goes back to BGR.",
        "asset": "HSV/image.jpg",
        "source_file": "HSV/hue.py",
        "packages": ["opencv-python"],
        "operation": "hue",
        "sample": "generated",
        "run_note": "Run uses a fixed shift of 60. The script above asks for the value with input().",
    },
    "saturation": {
        "number": "15",
        "title": "HSV: saturation",
        "category": "COLOR",
        "description": "Multiply the saturation channel to make the colors stronger or weaker.",
        "concept": "A multiplier above 1 boosts color purity, below 1 moves the image toward gray. np.clip keeps values inside 0-255.",
        "asset": "HSV/image.jpg",
        "source_file": "HSV/saturation.py",
        "packages": ["opencv-python"],
        "operation": "saturation",
        "sample": "generated",
        "run_note": "Run uses a fixed multiplier of 1.8. The script above asks for the value with input().",
    },
    "value": {
        "number": "16",
        "title": "HSV: value",
        "category": "COLOR",
        "description": "Add a constant to the value channel to brighten or darken the image.",
        "concept": "The value channel holds brightness. Adding to it brightens every pixel without changing its color.",
        "asset": "HSV/image.jpg",
        "source_file": "HSV/value.py",
        "packages": ["opencv-python"],
        "operation": "value",
        "sample": "generated",
        "run_note": "Run uses a fixed adjustment of +40. The script above asks for the value with input().",
    },
    "rle_encode": {
        "number": "17",
        "title": "RLE encode",
        "category": "COMPRESSION",
        "description": "Compress a text sample with run-length encoding.",
        "concept": "Every run of the same character becomes a count followed by the character, so AAAAAABBBCCDAA becomes 6A3B2C1D2A.",
        "kind": "text",
        "sample": "AAAAAABBBCCDAA",
        "source_file": "RLE/rle_encode.py",
        "packages": [],
        "operation": "rle_encode",
    },
    "rle_decode": {
        "number": "18",
        "title": "RLE decode",
        "category": "COMPRESSION",
        "description": "Rebuild the original text from run-length encoded data.",
        "concept": "Digits are collected as a count, and the next character is repeated that many times.",
        "kind": "text",
        "sample": "6A3B2C1D2A",
        "source_file": "RLE/rle_decode.py",
        "packages": [],
        "operation": "rle_decode",
    },
}


def blank_canvas(example_id: str):
    height, width = EXAMPLES[example_id]["canvas"]
    return np.ones((height, width, 3), dtype=np.uint8) * 255


def sample_image(width: int = 600, height: int = 600):
    """The color sample used by the grayscale and HSV examples."""
    hue = np.tile(np.linspace(0, 179, width, dtype=np.float32), (height, 1))
    sat = np.full((height, width), 175, dtype=np.float32)
    val = np.linspace(240, 150, height, dtype=np.float32)[:, None] * np.ones((1, width), dtype=np.float32)
    hsv = np.stack([hue, sat, val], axis=2).astype(np.uint8)
    image = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    shapes = [
        ((165, 200), 95, (250, 250, 250)),
        ((430, 175), 80, (250, 250, 250)),
        ((300, 400), 115, (20, 20, 20)),
        ((120, 450), 60, (130, 130, 130)),
        ((495, 420), 65, (20, 20, 20)),
    ]
    for center, radius, color in shapes:
        cv2.circle(image, center, radius, color, -1, lineType=cv2.LINE_AA)
    return image


def source_image(example_id: str):
    example = EXAMPLES[example_id]
    if "canvas" in example:
        return blank_canvas(example_id)
    path = ROOT / example["asset"]
    if not path.exists() and example.get("sample") == "generated":
        return sample_image()
    image_data = np.frombuffer(path.read_bytes(), dtype=np.uint8)
    image = cv2.imdecode(image_data, cv2.IMREAD_COLOR)
    if image is None:
        raise FileNotFoundError(f"Could not read example image: {path}")
    return image


def load_image(example_id: str, grayscale: bool = False):
    image = source_image(example_id)
    if grayscale:
        return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    return image


def rle_encode(data: str) -> str:
    encoding = ""
    prev_char = ""
    count = 1
    if not data:
        return ""
    for char in data:
        if char != prev_char:
            if prev_char:
                encoding += str(count) + prev_char
            count = 1
            prev_char = char
        else:
            count += 1
    encoding += str(count) + prev_char
    return encoding


def rle_decode(data: str) -> str:
    decoded = ""
    count = ""
    for char in data:
        if char.isdigit():
            count += char
        else:
            decoded += char * int(count)
            count = ""
    return decoded


def draw_clipped_lines(image):
    x_min, y_min = 100, 100
    x_max, y_max = 300, 300
    lines = (
        (50, 50, 350, 350, (255, 0, 0)),
        (150, 50, 150, 350, (0, 0, 255)),
    )
    for x1, y1, x2, y2, color in lines:
        if x1 < x_min: x1 = x_min
        if x2 > x_max: x2 = x_max
        if y1 < y_min: y1 = y_min
        if y2 > y_max: y2 = y_max
        cv2.line(image, (x1, y1), (x2, y2), color, 2)
    return image


def run_example(example_id: str, params: dict[str, Any] | None = None):
    example = EXAMPLES[example_id]
    params = params or {}
    operation = example["operation"]
    if example.get("kind") == "text":
        sample = example["sample"]
        output = rle_encode(sample) if operation == "rle_encode" else rle_decode(sample)
        return {"input": sample, "output": output}
    if "canvas" in example:
        image = blank_canvas(example_id)
        if operation == "line":
            return cv2.line(image, (50, 100), (450, 400), (0, 0, 255), 5)
        if operation == "circle":
            return cv2.circle(image, (250, 250), 100, (255, 0, 0), 5)
        if operation in {"clip_raw", "clip_window"}:
            cv2.rectangle(image, (100, 100), (300, 300), (0, 255, 0), 2)
            if operation == "clip_raw":
                cv2.line(image, (50, 50), (350, 350), (255, 0, 0), 2)
                cv2.line(image, (150, 50), (150, 350), (0, 0, 255), 2)
                return image
            return draw_clipped_lines(image)
        cv2.rectangle(image, (100, 100), (200, 200), (0, 255, 0), -1)
        if operation == "scale_factor":
            return cv2.resize(image, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_LINEAR)
        center = (image.shape[1] // 2, image.shape[0] // 2)
        rotation_matrix = cv2.getRotationMatrix2D(center, 45, 1.0)
        return cv2.warpAffine(image, rotation_matrix, (image.shape[1], image.shape[0]))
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
        angle = float(params.get("angle", 180))
        angle = max(0.0, min(360.0, angle))
        return imutils.rotate(image, angle)
    if operation == "resize":
        return imutils.resize(image, 100, 200)
    if operation == "translate":
        return imutils.translate(image, x=30, y=20)
    if operation == "brightness":
        return cv2.convertScaleAbs(image, alpha=1, beta=100)
    if operation == "to_gray":
        return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    if operation == "hue":
        channels = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.int32)
        channels[:, :, 0] = (channels[:, :, 0] + 60) % 180
        return cv2.cvtColor(channels.astype(np.uint8), cv2.COLOR_HSV2BGR)
    if operation == "saturation":
        channels = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.int32)
        channels[:, :, 1] = np.clip(channels[:, :, 1] * 1.8, 0, 255)
        return cv2.cvtColor(channels.astype(np.uint8), cv2.COLOR_HSV2BGR)
    if operation == "value":
        channels = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.int32)
        channels[:, :, 2] = np.clip(channels[:, :, 2] + 40, 0, 255)
        return cv2.cvtColor(channels.astype(np.uint8), cv2.COLOR_HSV2BGR)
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
            "/controls.css": (SITE / "controls.css", "text/css; charset=utf-8"),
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
            try:
                image = source_image(example_id)
            except (FileNotFoundError, KeyError):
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
            length = int(self.headers.get("Content-Length") or 0)
            params = json.loads(self.rfile.read(length) or b"{}") if length else {}
            if not isinstance(params, dict):
                params = {}
            result = run_example(example_id, params)
            if isinstance(result, dict):
                self.send_json({"text": result})
                return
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
