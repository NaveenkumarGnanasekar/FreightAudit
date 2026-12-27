import json, pathlib, sys
root = pathlib.Path(__file__).parents[1]
sys.path.insert(0, str(root / "backend"))
from app.audit.engine import audit
rows = json.loads((root / "data/synthetic/bills.json").read_text())
seen, tp, fp, fn = set(), 0, 0, 0
for r in rows:
    flagged = audit(r["bill"], r["contract"], r["proof"], seen)["status"] == "review"
    tp += bool(flagged and r["error"]); fp += bool(flagged and not r["error"]); fn += bool(not flagged and r["error"])
print(f"caught={tp} false_alarms={fp} missed={fn}")
