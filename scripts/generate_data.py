"""Make synthetic bills with planted overcharges."""
import json, random, pathlib
random.seed(7)
C = {"rate_per_t": 2400, "free_hours": 6, "detention_per_hour": 200}
rows = []
for i in range(500):
    wt = round(random.uniform(8, 25), 1)
    bill = {"vendor": "V1", "lr_no": f"LR{i:04}", "rate_per_t": 2400, "weight_t": wt, "detention": 0, "extras": 0}
    proof = {"weight_t": wt, "wait_hours": 3}
    error = random.choice([None] * 6 + ["rate", "weight", "detention", "extras"])
    if error == "rate": bill["rate_per_t"] += 250
    if error == "weight": bill["weight_t"] = round(wt + 1.5, 1)
    if error == "detention": bill["detention"] = 800
    if error == "extras": bill["extras"] = 500
    bill["total"] = round(bill["rate_per_t"] * bill["weight_t"] + bill["detention"] + bill["extras"], 2)
    rows.append({"bill": bill, "contract": C, "proof": proof, "error": error})
out = pathlib.Path(__file__).parents[1] / "data/synthetic/bills.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(rows, indent=1))
print(len(rows), "bills written")
