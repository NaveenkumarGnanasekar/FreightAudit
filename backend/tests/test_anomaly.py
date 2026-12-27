from app.anomaly.model import unusual

def test_needs_history_then_finds_the_odd_bill():
    normal = [{"rate_per_t": 2400, "weight_t": 10 + i % 8} for i in range(40)]
    assert unusual(normal[:5]) == []
    assert 40 in unusual(normal + [{"rate_per_t": 4000, "weight_t": 40, "detention": 5000}])
