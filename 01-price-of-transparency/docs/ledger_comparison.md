# Does blockchain change who gets paid?

For this policy, switching the ledger changed **zero of 467** initial decisions. A conventional database reproduced every payment and review. The choice of rule and the reliability of the temperature evidence still matter on either platform.

## Matched replay

Each [complete strawberry hour](../results/hourly_audit.csv) represents a separate hypothetical invoice. These hours are repeated observations within five eligible shipment records. They are neither independent journeys nor actual bills. At each of six ten-minute samples, count how many of nine positions exceed 4 °C. One rule flags any positive count, the other requires at least five. Three flagged samples trigger the respective rule. Agreement settles the invoice. Disagreement withholds only the disputed 20,000 units for review.

[Python and SQLite](../src/ledger_comparison.py) recompute both flags from the counts and check them against the audit table. The assessor supplies the same classification and provisional flag to both systems. SQLite calculates state and credit in generated columns. The [Solidity test](../contract/test/Parity.t.sol) deploys a fresh [Shipment](../contract/src/Shipment.sol) instance per hour, submits the assessment and checks its state, credit and stored digest against the [SQLite export](../results/receipts/sqlite.json). Only initial decisions are paired. Later rulings and appeals have no observed outcomes.

| Initial state | SQLite | Local EVM | Credit per case | Awaiting review per case |
| --- | ---: | ---: | ---: | ---: |
| Paid | 281 | 281 | 100,000 | 0 |
| Deducted | 14 | 14 | 80,000 | 0 |
| Review | 172 | 172 | 80,000 | 20,000 |

Both paths rejected **467 of 467** attempts in each of four separate controls, covering a different caller, a wrong terms commitment, a duplicate submission and a submission exactly at the exclusive deadline. Each also detected **467 of 467** altered copies when the test compared their digest with the stored reference. The evidence here is the UTF-8 audit row, in header order, comma-separated without a line ending. Appending one space tests byte-level change detection. The check occurs during audit. Neither system independently verifies the underlying temperatures or detects an assessor who initially submits the wrong classification.

## What changes with the ledger?

- **SQLite** depends on an application that identifies the caller, supplies elapsed time and controls database access. A central operator can provide third-party auditability through independently retained receipts and signed or externally witnessed logs.
- **Solidity** checks the caller address and block time under the contract rules. With independently operated validators, parties could verify the same ordered commitments and state transitions without giving one trading partner sole control of the record. This local EVM has no such validator network. It tests execution only. Both designs still need authentic observations, access to the evidence, accountable reviewers and an agreed policy.

The Foundry run measured **829,233 gas** per new instance and **72,652 gas** per valid submission on average, rounded down. These are local `gasleft()` differences around creation and submission inside one test loop, with Solidity 0.8.30, optimizer off and Cancun semantics. The calls use the same test transaction and include caller overhead. They omit separate transaction fees, consensus and finality. Deployment per hour is an experimental isolation choice. An in-memory SQLite run offers no comparable network cost. No monetary or speed advantage follows from this comparison.

## Reproduce offline

From the project root, use Python 3.10+ with SQLite 3.31+ and Foundry 1.7.1 with Solidity 0.8.30 installed locally. The Python step regenerates the fixture. The second step verifies parity. Repeating only the Solidity test checks the stored fixture.

```sh
python3 src/ledger_comparison.py
cd contract
forge test --offline --match-contract ParityTest -vv
```
