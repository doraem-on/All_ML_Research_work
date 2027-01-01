# Settlement on a local EVM

This prototype separates a temperature decision from the decision to withhold payment. It uses integer accounting units. It has no deposits, withdrawals, live network calls or tokens.

## Reproduce

With Foundry 1.7.1, run these commands in this directory. Forge downloads Solidity 0.8.30 on first use. Later runs can use `forge test --offline`.

```sh
forge fmt --check
forge test -vv
```

The tests run on an in-memory EVM. They cover pass and deduction, the twelve combinations of incomplete evidence, predicted result and reviewer ruling, incorrect commitments, unauthorized calls, repeat decisions and both deadline boundaries.

## Evidence and decisions

Use one instance per hypothetical shipment. Before the journey, the parties agree on a file containing the sensor IDs and locations, measurement type, sampling schedule, exposure rule, uncertainty treatment, payment terms and decision deadlines. Its SHA-256 digest goes into `terms` at construction along with two different addresses and the two deadlines. Keep the exact file bytes for audit.

The off-chain evaluator computes the proposed breach flag and evidence category. The assessor supplies the original terms digest, a SHA-256 digest of the assessment record (including the trace digest, rule, data gaps and any model version), the category and the flag. Both digests are 32-byte values. The contract records the evidence digest and emits the assessment. The tests use synthetic commitments to exercise the control flow independently of any temperature analysis.

| Classification supplied by assessor | Breach flag | State | Total credited |
| --- | --- | --- | ---: |
| `Observed` with conclusive, complete evidence | false | Paid | 100,000 |
| `Observed` with conclusive, complete evidence | true | Deducted | 80,000 |
| `Missing`, `Uncertain` or `ModelOnly` | either | Review | 80,000 |

During review, only the remaining 20,000 is in dispute. A separate reviewer records the digest of the ruling and either confirms the deduction or releases the balance. If the assessor or reviewer misses their respective deadline, anyone can call `expire()` to credit the full amount. The deadline itself does not run code. `credited` is cumulative, so moving from 80,000 to 100,000 adds 20,000.

These are illustrative policy choices. The off-chain assessor can mislabel evidence, and different addresses cannot guarantee independent governance. Digests let an auditor check supplied records later if the records remain available. They cannot establish the accuracy of a sensor or the merits of a ruling. The contract enforces decision paths and deadlines only. Actual agricultural use would require agreed rules for appeals, evidence access, reviewer selection and accountability.
