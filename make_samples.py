"""Create the color sample image used by the grayscale and HSV examples.

The web lab generates this image on the fly, so the site does not need the files.
Run this once if you want the same image.jpg sitting next to the example scripts:

    python make_samples.py
"""

from pathlib import Path

import cv2

from image_lab import sample_image

for target in ("Convert/image.jpg", "HSV/image.jpg"):
    path = Path(target)
    path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(path), sample_image())
    print(f"wrote {path}")
