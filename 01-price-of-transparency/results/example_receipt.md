# Why is part of this payment on hold?

Strawberry record **S3**, starting at elapsed minute **1800**. This is a simulated invoice based on a published temperature grid.

**Released 80,000 · Held 20,000 · Deducted 0** in accounting units.

A sample counts only above 4 °C. Three of the six samples must qualify. The two clauses disagree, so the disputed 20% awaits review.

| Position in °C | +0 min | +10 | +20 | +30 | +40 | +50 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Front Top | 4.2 | 4.1 | 4.1 | 4.1 | 4.1 | 4.2 |
| Front Middle | 1.9 | 1.9 | 1.9 | 1.9 | 1.9 | 1.9 |
| Front Bottom | 2.4 | 2.4 | 2.4 | 2.4 | 2.4 | 2.4 |
| Middle Top | 2.6 | 2.6 | 2.6 | 2.6 | 2.6 | 2.7 |
| Middle Middle | 1.1 | 1.1 | 1.1 | 1.1 | 1.1 | 1.1 |
| Middle Bottom | 0.9 | 0.9 | 1 | 0.9 | 1 | 0.9 |
| Rear Top | 2.7 | 2.7 | 2.7 | 2.7 | 2.7 | 2.7 |
| Rear Middle | 2 | 2 | 2 | 2 | 2 | 2 |
| Rear Bottom | 2.3 | 2.2 | 2.2 | 2.2 | 2.2 | 2.2 |

Only **Front Top** changes the any-sensor decision if omitted. Preserve the original record and check that device first.

- **Any sensor.** All six samples qualify. A common fall of at least 0.1 °C would clear the hour.
- **Five of nine sensors.** No sample qualifies. A common rise of more than 1.8 °C would trigger the clause.

These are sensitivity checks. No correction has been applied.

For a challenge, quote the record and elapsed minute above. Request the agreed sensor map, the calibration record, the handover times and the fruit inspection. A cooperative representative could deliver this printed receipt to the reviewer. No phone is needed for that proposed route.

[Agreed terms](receipts/terms.json) · [Temperature record](receipts/split.json) · [All 467 calculations](decision_receipts.csv)
