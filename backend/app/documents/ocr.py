import pypdfium2 as pdfium
import pytesseract
from PIL import Image, ImageOps
from app.documents.preprocess import clean

def pages(path: str):
    if path.lower().endswith(".pdf"):
        pdf = pdfium.PdfDocument(path)
        for i in range(min(len(pdf), 5)):  # first 5 pages
            yield pdf[i].render(scale=300 / 72).to_pil()
    else:
        yield ImageOps.exif_transpose(Image.open(path))

def read_lines(path: str) -> list[tuple[str, float]]:
    """Return (text, confidence) for each line; confidence is its weakest word."""
    out = []
    for img in pages(path):
        d = pytesseract.image_to_data(clean(img), config="--psm 6",
                                      output_type=pytesseract.Output.DICT)
        lines = {}
        for i, word in enumerate(d["text"]):
            if word.strip():
                key = (d["block_num"][i], d["par_num"][i], d["line_num"][i])
                lines.setdefault(key, []).append((word, float(d["conf"][i])))
        out += [(" ".join(w for w, _ in ws), min(c for _, c in ws)) for ws in lines.values()]
    return out
