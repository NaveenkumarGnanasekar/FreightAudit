import shutil
import pytest
from PIL import Image, ImageDraw, ImageFont
from app.documents.extract import extract

def test_fields_and_kg_conversion():
    f = extract("weight_slip", [("LR No: LR-101", 95), ("Gross Weight: 30000 kg", 95), ("Net Weight: 18200 kg", 60)])
    assert f["lr_no"]["value"] == "LR-101"
    assert f["weight_t"]["value"] == 18.2 and f["weight_t"]["needs_review"]

def test_missing_field_needs_review():
    assert extract("bill", [])["total"]["needs_review"]

@pytest.mark.skipif(not shutil.which("tesseract"), reason="Tesseract not installed")
def test_real_ocr(tmp_path):
    from app.documents.ocr import read_lines
    img = Image.new("RGB", (1200, 500), "white")
    ImageDraw.Draw(img).multiline_text((40, 40), "Transporter: Sri Ganesh Roadways\nLR No: LR1001\nWeight: 20 t\nRate per tonne: 2650\nTotal: 53,000",
                                       fill="black", font=ImageFont.load_default(size=40), spacing=30)
    img.save(tmp_path / "bill.png")
    f = extract("bill", read_lines(str(tmp_path / "bill.png")))
    assert f["total"]["value"] == 53000 and f["lr_no"]["value"] == "LR1001"

def test_unread_charge_is_flagged_when_total_does_not_add_up():
    lines = [("Weight: 10", 95), ("Rate: 2400", 95)]
    assert extract("bill", lines + [("Total: 24800", 95)])["detention"]["needs_review"]
    assert not extract("bill", lines + [("Total: 24000", 95)])["detention"]["needs_review"]
