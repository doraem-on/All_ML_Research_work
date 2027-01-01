# What should a grower be able to challenge?

The first disputed strawberry hour puts one sensor just above 4 °C while the eight others stay at or below 2.7 °C. The [receipt for that hour](../results/example_receipt.md) is a useful starting point for a discussion between a cooperative, a carrier and a buyer. Which part of this record would justify taking 20% of the payment?

This study fits the proposed volume *AI and Blockchain for Sustainable Agricultural Value Chains* through a specific problem of coordination. Traceability gives trading partners a record. AI may help when part of the record is missing. A smart contract can decide how much to release and when. A grower still needs a way to see, question and correct the evidence. We quantify payment sensitivity and review workload. We have no evidence of changes in food waste, emissions, actual income or unfair treatment.

Read the [original analysis](report.md) for the sampling design, earlier experiments and related work. The [follow-up protocol](extension-design.md) records the seven questions and exploratory additions. The primary comparison uses the same 467 complete hours across five eligible strawberry recordings. At each of six ten-minute samples, count sensors strictly above 4 °C. The any-sensor clause needs one, and the majority clause needs more than half. An hour qualifies at three or more such samples. These are illustrative terms. Harvest, cooling and possible periods beyond custody are included. Adjacent hours and alternative layouts reuse the same underlying conditions.

## 1. Which mistakes should the model avoid?

We removed each of nine positions for an hour in turn. Each of the 4,203 replays has a known reference decision from the full published grid. Under the any-sensor clause, the other eight positions already prove 1,559 flags. The missing position could still matter in 2,644 cases, including 115 actual reference flags.

We trained a logistic regression on the unresolved cases in four recordings, held the fifth out and rotated through all five. Inputs are the missing location, summaries of the eight peers and their six maxima, including the number of hot samples. Scaling and fitting use training data only. We then tried adding the missing position’s own temperature 60 minutes before the start of the outage and whether it exceeded 4 °C. This addition followed the weak result for the peers alone. We also tried carrying forward the single earlier reading. Either history method requires a complete immediately preceding hour. The forced-decision fallback for unavailable history is the peer median.

| Forced decision, same 4,203 outages | Extra deductions | Missed flags | Disagreements |
| --- | ---: | ---: | ---: |
| Median of remaining sensors | 0 | 115 | 115 |
| Ridge temperature estimate | 117 | 102 | 219 |
| Logistic model using peers and position | 110 | 113 | 223 |
| Carry forward the reading from an hour earlier | 49 | 12 | 61 |
| Logistic model with that history | 15 | 60 | 75 |

A single warm corner explains why the other sensors can be poor substitutes. The peer median never exceeds the maximum peer temperature. The ridge model reduced root mean squared error from 3.12 to 2.55 °C but introduced 117 extra deductions in exchange for 13 fewer misses. With the one-hour history, simple persistence made fewer total mistakes than logistic regression. The model made 34 fewer extra deductions and missed 48 more flags than persistence. Choosing between them requires a judgment about who bears each cost.

For model score *p*, an extra deduction costing *E* and a missed flag costing *M*, the two estimated losses are *(1 − p)E* for deducting and *pM* for clearing. Use the smaller one and clear ties. We vary the cost ratio at decision time, following the expected-loss approach described by [Elkan (2001)](https://ijcai.org/proceedings/2001/133). These weights are scenarios. A unit of loss has no measured monetary value here.

- If a missed flag costs five times an extra deduction, the history model gives 18 extras and 14 misses, or **88 loss units**. Persistence gives 109 and the median gives 575.
- If an extra deduction costs five times a miss, the same model gives 12 extras and 93 misses, or **153 units**. The median gives 115 and persistence gives 257.

On the unresolved rows, the mean squared error of the probability score (Brier score) was 0.0654 for the peer model, 0.0422 for the training-fold prevalence and 0.0171 for the history policy. The last includes one fallback scored zero. The history policy performs poorly in S6. These five folds cannot establish calibration in new settings. The ten-minute sensitivity run gives 28 forced disagreements for logistic regression and 40 for persistence. The released data include interpolation over short gaps. A ten-minute lag could indirectly use the masked period, so we emphasize 60 minutes. Even the longer lag tests a retrospective outage on an aligned grid. Live validation requires timestamped raw readings.

[Model code](../src/costs.py) · [All predictions](../results/outage_scores.csv) · [Scores by recording](../results/calibration.csv) · [Costs and outcomes](../results/cost_policies.csv)

## 2. How much does choosing the sensor matter?

| How one location is picked | Flags when seeking fewer | Flags when seeking more |
| --- | ---: | ---: |
| Train on other records, freeze for each unseen record | 17 | 21 |
| Pick one fixed location with hindsight over the whole sample | 14 | 88 |
| Pick one location separately after seeing each record | 14 | 145 |
| Pick one location separately after seeing each hour | 14 | 186 |

These are counts out of 467. Only the first row tests selection on previously unseen records. We minimize or maximize training flags and break ties by column order. The strategies can reverse their order outside training. For example, three positions chosen for fewer flags produced 145 on held-out hours, against 68 for the strategy seeking more. S5 alone contributed 69 versus three. We do not know how anyone actually chose sensors. The other rows are bounds on what someone could report if given discretion. Agreeing positions, time windows and allowable substitutions before dispatch makes this discretion visible.

[All 511 layouts grouped by size](../results/selection.csv) · [Each held-out choice](../results/selection_folds.csv)

## 3. What could extra monitoring cost?

![For six qualifying hours, switching to nine loggers costs USD 847 under the any-sensor clause. The majority clause gains USD 353 over the full series but loses USD 92 in the first 48 hours.](../results/invoice.png)

Use one hypothetical USD 10,000 invoice per eligible recording and at most one 20% deduction. Each recording receives equal weight and the selected layout stays fixed throughout a record. The required hours can be separated. For one sensor, average over all nine positions. Include a [retail equipment proxy](../data/README.md#equipment-price) of USD 169.99 per ten single-use loggers, assuming leftover units are used on other loads. Eight more cost USD 135.992 before rounding. A buyer paying for equipment would remove this expense from the grower calculation. Hardware savings, avoided spoilage, labour and connectivity benefits or expenses would require separate evidence.

| Six qualifying hours, all complete observations | Charged / possible | Mean deduction | Change in net receipt vs one sensor |
| --- | ---: | ---: | ---: |
| One location, uniformly selected | 11 / 45 | USD 488.89 | — |
| Nine, any sensor | 3 / 5 | USD 1,200.00 | −USD 847.10 |
| Nine, majority | 0 / 5 | USD 0.00 | +USD 352.90 |

For the any-sensor rule, the extra expected deduction of USD 711.11 and extra devices together require USD 847.10 in other grower benefits to break even. The majority calculation saves USD 488.89 before devices. With only one flagged hour required, every placement flags every record. In that case only the hardware cost changes.

The first 48 elapsed hours provide only **169** complete hours, unevenly spread across the five series. Under the six-hour trigger, one placement in one record qualifies for the single sensor, S3 alone qualifies under any of nine, and none qualify under majority. The two net changes become **−USD 491.55 and −USD 91.55**. Neither window is a verified handover interval. The reversal is a reason to write down the interval before agreeing who pays.

[Full table with 5% and 20% deductions, one, three and six qualifying hours, two time windows and all layout sizes](../results/invoice_cost.csv)

## 4. Can a grower reproduce the decision?

The [offline explorer](../results/explorer.html) displays votes, a printable receipt, a text export and steps to challenge the evidence. For any sensor take the highest reading at each sample. For a nine-sensor majority take the fifth highest. In each case the third highest of the six sample statistics is the precise cutoff. The clause flags only when that value exceeds the contract limit.

The [S3 example](../results/example_receipt.md) has cutoffs of 4.1 and 2.2 °C. Subtracting 0.1 °C everywhere clears the first clause. To trigger the second requires adding **more than** 1.8 °C. Only the front top position reverses the first decision if omitted. This identifies evidence to check for a calibration problem or misplaced sensor. Keep the original evidence. Altering the data would invalidate the audit.

Of the 172 disputed hours, 115 depend on a single position in the sense that removing that one reverses the any-sensor flag. The [467 receipts](../results/decision_receipts.csv) identify such positions, show six vote counts and split the 100,000 accounting units into amounts released, held and deducted. Each hour is a separate policy illustration. Never add these hourly payments to the invoice experiment.

## 5. When should the system wait?

[Selective prediction research](https://proceedings.mlr.press/v97/geifman19a.html) motivates reporting how much a model decides alongside how often it disagrees. Here we use a transparent threshold. Refer when even the cheaper automatic action has estimated loss above a chosen review fee. In the history model also refer unresolved cases without history. The simpler comparator refers only unresolved cases where the previous reading was above 4 °C or unavailable. It was added after inspecting the model results.

| Equal error costs, review fee 0.10 | Automatic | Referred | Extra | Missed | Loss with perfect review | Expected loss with 5% review error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| History model, always decide | 4,203 | 0 | 15 | 60 | 75.00 | 75.00 |
| History model with review | 4,110 | 93 | 10 | 13 | 32.30 | 36.95 |
| Simple prior-reading rule with review | 4,050 | 153 | 0 | 11 | 26.30 | 33.95 |

Of 75 disagreements the forced history model would make, 52 landed in its review queue. The simpler rule used 60 more reviews and left 12 fewer automatic disagreements. It had lower scenario loss at this fee under both reviewer assumptions. No human adjudications were observed. The second loss column assumes a 5% chance of reversing the reference outcome in either direction. Errors among automatic decisions exclude referred cases. In S5 the model referred 64 of its 93 total cases, while S6 supplied six of ten extra automatic deductions. Replays are dependent. Neither policy has demonstrated a real-world reduction in wrongful deductions.

The [full comparison](../results/cost_policies.csv) varies the review fee and error weights. These model policies are separate from the contract demonstration, which always refers model-only evidence.

## 6. Who can afford a gap or challenge a decision?

Keep all nine planned positions in the denominator. Hide zero, one, three or all nine channels for an hour. Enumerate every such mask within each complete hour. Compute both extremes by treating missing votes as cold and then hot. When the outcomes coincide, missing evidence cannot change that clause. A policy referring every incomplete hour would delay every outage.

| Missing channels | Replays | Undecidable under any sensor | Undecidable under majority |
| ---: | ---: | ---: | ---: |
| 0 | 467 | 0 | 0 |
| 1 | 4,203 | 2,644 (62.9%) | 25 (0.6%) |
| 3 | 39,228 | 26,978 (68.8%) | 3,270 (8.3%) |
| 9 | 467 | 467 | 467 |

In the one-channel, any-sensor case, withholding the entire 100,000-unit invoice in unresolved cases freezes 62,907 units per replay on average. Reserving the contested fifth freezes 12,581. Majority voting can miss localized heat. Its low review rate alone cannot establish better product protection. A network outage might also leave a retrievable log on the device. These are evidence gaps at decision time. The [stress test](../results/outage_burden.csv) assigns no actual failure rate to farmers.

In a separate [2019 survey from 20 Odisha villages](../data/FARM_ACCESS.md), 227 of 368 household heads operating under 2.5 acres owned a phone compared with 79 of 96 at ten acres or above. Of 465 advisory-service subscribers, 111 lived in households whose head did not own a phone. A producer organisation helped members use that service. This motivates a printed receipt and representative-assisted challenge. The survey does not measure appeal success, internet quality, personal smartphone access, sensor failure or deductions. It cannot connect farm size to the cargo records or identify discrimination.

## 7. Does the ledger change the decision?

The [SQLite and Solidity comparison](ledger_comparison.md) produced **281 full payments, 14 deductions and 172 reviews** in both systems. Their state, initial credit and audit digest agreed for every complete hour. A reviewer can release or deduct the disputed 20% in the local smart contract. A timeout can be invoked to release it. These later actions were tested with synthetic rulings. The two ledgers received the same initial assessment. Changing the ledger alone could not repair a bad measurement. The [original sensitivity run](../results/policy.csv) shows how much the evidence policy matters. A common ±0.6 °C sensitivity band increased referrals from 172 to 275.

A shared record could help parties verify that the same terms were used throughout a dispute. Neither prototype establishes a network advantage, a fair ruling, the identity of the responsible party or the condition of the fruit. The next empirical test is a [prospective, parallel replay with inspected lots](report.md#what-would-establish-actual-unfairness), without changing actual grower payments.
