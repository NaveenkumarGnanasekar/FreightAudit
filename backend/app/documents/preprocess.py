"""Clean a scan before OCR: upscale, denoise, straighten."""
import numpy as np
from PIL import Image, ImageChops, ImageFilter, ImageOps

def skew_angle(img) -> float:
    small = img.copy()
    small.thumbnail((800, 800))
    ink = small.point(lambda p: 255 if p < 128 else 0)
    # straight text gives sharp differences between rows with and without ink
    def score(a):
        return np.var(np.asarray(ink.rotate(a, fillcolor=0), dtype=float).sum(axis=1))
    return float(max(np.arange(-5, 5.25, 0.25), key=score))

def clean(img):
    img = ImageOps.grayscale(img)
    if img.width < 1600:
        k = 1600 / img.width
        img = img.resize((1600, round(img.height * k)), Image.LANCZOS)
    noise = np.asarray(ImageChops.difference(img, img.filter(ImageFilter.MedianFilter(3))), dtype=float).mean()
    if noise > 8:
        img = img.filter(ImageFilter.GaussianBlur(1.5)).filter(ImageFilter.MedianFilter(5))
        img = ImageOps.autocontrast(img, cutoff=2).point(lambda p: 255 if p > 140 else 0)
    angle = skew_angle(img)
    if abs(angle) >= 0.5:
        img = img.rotate(angle, resample=Image.BICUBIC, expand=True, fillcolor=255)
    return img
