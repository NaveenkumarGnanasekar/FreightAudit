"""Advisory only: points at unusual bills. It never changes an amount or status."""
import numpy as np
from sklearn.ensemble import IsolationForest

MIN_BILLS = 20

def unusual(bills: list[dict]) -> list[int]:
    """Indexes of bills that look unlike the rest."""
    if len(bills) < MIN_BILLS:
        return []
    x = np.array([[b.get("rate_per_t", 0), b.get("weight_t", 0), b.get("detention", 0), b.get("extras", 0)] for b in bills])
    model = IsolationForest(contamination=0.05, random_state=0).fit(x)
    return [int(i) for i in np.where(model.predict(x) == -1)[0]]
