"""End-to-end check on generated scans: image -> OCR -> fields -> audit rules."""
import os, random, sys, tempfile
from multiprocessing import Pool
from pathlib import Path
os.environ["OMP_THREAD_LIMIT"] = "1"
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from app.audit.engine import audit
from app.documents.extract import extract
from app.documents.ocr import read_lines

CONTRACT = {"rate_per_t": 2400, "free_hours": 6, "detention_per_hour": 200}
CONDITIONS = ["clean", "tilted", "blurred", "noisy", "low_res"]
SETS = 24  # per condition

def degrade(im, how, rng):
    if how == "tilted":
        return im.rotate(rng.choice([-1, 1]) * rng.uniform(1.5, 4), expand=True, fillcolor=255)
    if how == "blurred":
        return im.filter(ImageFilter.GaussianBlur(rng.uniform(1.2, 2.2)))
    if how == "noisy":
        return Image.blend(im, Image.effect_noise(im.size, 90), 0.35)
    if how == "low_res":
        return im.resize((im.width * 2 // 5, im.height * 2 // 5))
    return im

def make(job):
    how, i = job
    rng = random.Random(f"v2-{how}-{i}")
    weight, lr = round(rng.uniform(8, 25), 1), f"LR{rng.randint(1000, 9999)}"
    error = rng.choice([None, None, "rate", "weight", "detention", "extras"])
    rate = 2400 + (250 if error == "rate" else 0)
    billed = round(weight + (1.5 if error == "weight" else 0), 1)
    det, extra = (800 if error == "detention" else 0), (500 if error == "extras" else 0)
    total = round(rate * billed + det + extra)
    alt = i % 2  # two label styles
    docs = {
        "bill": ([f"{'Vendor' if alt else 'Transporter'}: Sri Ganesh Roadways", f"{'LR Number' if alt else 'LR No'}: {lr}",
                  f"{'Charged Weight' if alt else 'Weight (t)'}: {billed}", f"{'Rate per MT' if alt else 'Rate per tonne'}: {rate}",
                  f"Detention charges: {det}", f"Other charges: {extra}", f"{'Grand Total' if alt else 'Total'}: {total:,}"],
                 {"lr_no": lr, "weight_t": billed, "rate_per_t": rate, "detention": det, "extras": extra, "total": total}),
        "pod": ([f"LR No: {lr}", "Waiting hours: 3", "Shortage: 0"], {"lr_no": lr, "wait_hours": 3, "shortage_t": 0}),
        "weight_slip": ([f"LR No: {lr}", "Date: 20-12-2026", f"Net Weight: {round(weight * 1000)} kg"],
                        {"lr_no": lr, "trip_date": "20-12-2026", "weight_t": weight}),
    }
    read, results, needs_person = {}, [], False
    with tempfile.TemporaryDirectory() as tmp:
        for kind, (lines, truth) in docs.items():
            im = Image.new("L", (1240, 800), 255)
            draw = ImageDraw.Draw(im)
            for n, line in enumerate(lines):
                draw.text((80, 60 + n * 90), line, font=ImageFont.load_default(size=34), fill=0)
            path = os.path.join(tmp, kind + ".png")
            degrade(im, how, rng).save(path)
            got = extract(kind, read_lines(path))
            for name, want in truth.items():
                f = got[name]
                results.append((f["value"] == want, f["needs_review"]))
                needs_person |= f["needs_review"]
            read[kind] = {k: f["value"] for k, f in got.items() if f["value"] is not None}
    outcome = "to_person"
    if not needs_person:
        try:
            status = audit({"vendor": "V", **read["bill"]}, CONTRACT, {**read["pod"], **read["weight_slip"]}, set())["status"]
            outcome = {(True, "review"): "caught", (True, "pass"): "missed",
                       (False, "review"): "false_alarm", (False, "pass"): "correct_pass"}[(bool(error), status)]
        except KeyError:  # an optional field was not found
            outcome = "to_person"
    return how, results, outcome

if __name__ == "__main__":
    with Pool() as pool:
        runs = pool.map(make, [(c, i) for c in CONDITIONS for i in range(SETS)])
    names = ["caught", "missed", "false_alarm", "correct_pass", "to_person"]
    lines = ["# Evaluation on generated scans", "", f"{SETS} document sets per condition. Synthetic data only.", "",
             "| Condition | Fields correct | Wrong but not flagged | " + " | ".join(names) + " |",
             "|" + "---|" * (len(names) + 3)]
    for c in CONDITIONS:
        mine = [r for r in runs if r[0] == c]
        fields = [f for r in mine for f in r[1]]
        ok = 100 * sum(f[0] for f in fields) / len(fields)
        silent = sum(1 for good, flagged in fields if not good and not flagged)
        lines.append(f"| {c} | {ok:.1f}% | {silent} | " + " | ".join(str(sum(r[2] == n for r in mine)) for n in names) + " |")
    report = "\n".join(lines) + "\n"
    (ROOT / "docs/evaluation_results.md").write_text(report)
    print(report)
