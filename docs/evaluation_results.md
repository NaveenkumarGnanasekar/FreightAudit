# Evaluation on generated scans

24 document sets per condition. Synthetic data only.

| Condition | Fields correct | Wrong but not flagged | caught | missed | false_alarm | correct_pass | to_person |
|---|---|---|---|---|---|---|---|
| clean | 100.0% | 0 | 15 | 0 | 0 | 7 | 2 |
| tilted | 96.9% | 5 | 4 | 0 | 1 | 2 | 17 |
| blurred | 99.3% | 0 | 13 | 0 | 0 | 4 | 7 |
| noisy | 4.9% | 34 | 0 | 0 | 0 | 0 | 24 |
| low_res | 91.3% | 1 | 0 | 0 | 0 | 0 | 24 |
