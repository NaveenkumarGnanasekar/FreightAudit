"""Deterministic freight audit rules. No LLM touches the money."""
from decimal import Decimal

def D(v): return Decimal(str(v or 0))

def audit(bill: dict, contract: dict, proof: dict, seen: set) -> dict:
    findings = []
    def flag(rule, amount, note):
        findings.append({"rule": rule, "excess": float(amount), "note": note})

    key = (bill["vendor"], bill["lr_no"].strip().upper())
    if key in seen:
        flag("duplicate", D(bill["total"]), "LR already billed")
    seen.add(key)

    rate, billed_rate = D(contract["rate_per_t"]), D(bill["rate_per_t"])
    weight = max(D(proof["weight_t"]), D(contract.get("min_weight_t")))
    billed_weight = D(bill["weight_t"])
    if billed_rate > rate:
        flag("rate", (billed_rate - rate) * billed_weight, f"contract rate {rate}")
    if billed_weight > weight:
        flag("weight", (billed_weight - weight) * min(rate, billed_rate), f"payable weight {weight} t")

    hours = max(D(proof.get("wait_hours")) - D(contract.get("free_hours")), D(0))
    allowed = hours * D(contract.get("detention_per_hour"))
    if D(bill.get("detention")) > allowed:
        flag("detention", D(bill["detention"]) - allowed, f"allowed {allowed}")
    if D(bill.get("extras")) > D(contract.get("allowed_extras")):
        flag("extras", D(bill["extras"]) - D(contract.get("allowed_extras")), "unapproved charges")
    if D(proof.get("shortage_t")) > 0:
        flag("shortage", 0, "shortage on POD, review manually")

    status = "review" if findings else "pass"
    return {"status": status, "findings": findings}
