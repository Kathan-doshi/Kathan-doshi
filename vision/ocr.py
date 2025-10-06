from __future__ import annotations
import pytesseract
from PIL import Image
import numpy as np


def ocr_image(image_bgr) -> str:
    if image_bgr is None:
        return ""
    image_rgb = image_bgr[:, :, ::-1]
    pil = Image.fromarray(image_rgb)
    text = pytesseract.image_to_string(pil)
    return text
