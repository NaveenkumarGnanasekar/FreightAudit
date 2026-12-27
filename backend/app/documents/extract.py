"""Label-based field extraction. Works on 'Label: value' layouts only."""
import re

NUM = r"(?:rs\.?|inr|₹)?\s*([\d,]+(?:\.\d+)?)"
SEP = r"\s*(?:\([^)]*\))?\s*[:\-=]?\s*"
LR = ("lr_no", r"\bL\.?R\.?\s*(?:no|number)\.?" + SEP + r"([A-Z0-9/\-]+)")
FIELDS = {
    "bill": [("vendor", r"(?:transporter|vendor)" + SEP + r"(.+)"), LR,
             ("weight_t", r"(?:charged\s*)?weight" + SEP + NUM),
             ("rate_per_t", r"rate(?:\s*per\s*(?:ton(?:ne)?|MT))?" + SEP + NUM),
             ("detention", r"detention(?:\s*charges?)?" + SEP + NUM),
             ("extras", r"(?:other|extra)\s*charges?" + SEP + NUM),
             ("total", r"(?:grand\s*)?total(?:\s*amount)?" + SEP + NUM)],
    "pod": [LR, ("wait_hours", r"(?:waiting|detention)\s*(?:hours|time)" + SEP + NUM),
            ("shortage_t", r"shortage" + SEP + NUM)],
    "weight_slip": [LR, ("trip_date", r"\bdate" + SEP + r"(\d{2}[-/]\d{2}[-/]\d{4})"),
                    ("weight_t", r"net\s*(?:weight|wt\.?)" + SEP + NUM)],
}
OPTIONAL = {"detention", "extras"}
MIN_CONFIDENCE = 65

def extract(doc_type: str, lines: list[tuple[str, float]]) -> dict:
    result = {}
    for name, pattern in FIELDS[doc_type]:
        field = {"value": None, "confidence": 0, "needs_review": name not in OPTIONAL}
        for text, conf in lines:
            m = re.search(pattern, text, re.I)
            if not m:
                continue
            value = m.group(1).strip()
            if name not in ("vendor", "lr_no", "trip_date"):
                value = float(value.replace(",", ""))
                if name.endswith("_t") and re.search(r"\bkgs?\b", text, re.I):
                    value /= 1000
            field = {"value": value, "confidence": round(conf), "needs_review": conf < MIN_CONFIDENCE}
            break
        result[name] = field
    if doc_type == "bill":
        flag_unread_charges(result)
    return result

def flag_unread_charges(f: dict) -> None:
    """A charge that was not read is safe to skip only if the total adds up without it."""
    missing = [n for n in OPTIONAL if f[n]["value"] is None]
    v = {n: f[n]["value"] or 0 for n in ("weight_t", "rate_per_t", "detention", "extras", "total")}
    gap = v["total"] - v["weight_t"] * v["rate_per_t"] - v["detention"] - v["extras"]
    if missing and abs(gap) > 1:
        for n in missing:
            f[n]["needs_review"] = True
