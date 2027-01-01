# The Price of Transparency in Agricultural Smart Contracts

*Exploratory research report · Reproducible analysis of public cold-chain records · 1 January 2027*

**Companion analysis.** The [seven follow-up experiments](extensions.md) extend this report with cost-sensitive AI, strategic sensor selection, equipment costs, receipts, review decisions, access and a matched ledger comparison. They also add apple temperatures and a separate Odisha survey. The [abstract](../submission/abstract.md) covers both stages.

Thirty hours into strawberry record S3, the front top logger reads 4.2, 4.1, 4.1, 4.1, 4.1 and 4.2 °C. The other eight positions stay at or below 2.7 °C. A grower could be credited 80,000 or 100,000 units for these exact readings, depending on how a contract treats the warm corner. The readings come from the [published temperature grid](../data/STRAWBERRY.md). The invoice is hypothetical. We selected [this example](../results/receipts/split.json) because it is the first eligible hour in which our two clauses disagree.

## Research question

What happens when a cold-chain alert becomes a payment condition? Research on [pallet sensing](https://doi.org/10.1016/j.ijrefrig.2017.01.025) examines how well one measurement represents the temperature field. [Strawberry logistics prototypes](https://doi.org/10.3389/fsufs.2023.1294829) demonstrate blockchain transactions and refunds. [Governance research](https://doi.org/10.3389/fbloc.2026.1762861) proposes quality checks and arbitration. Our [targeted review](literature.md) led to a narrower question about the decision connecting these systems. For unchanged cargo records, how often does changing the observation process or contract wording change the amount credited?

We distinguish three questions. Is the measurement genuine? Does the chosen rule give a stable answer? Is the deduction justified by actual damage and responsibility? Our experiments address the second. The first needs device validation and the third needs evidence beyond temperature.

## Evidence and exclusions

| Evidence | Analytical unit | Permitted interpretation |
| --- | --- | --- |
| [Li et al. (2026)](https://huggingface.co/datasets/NifferLi/cold-chain-strawberry-sensors/tree/49721d635f18a266d0131c658b7af1621b674792), based on [Abdella et al. (2021)](https://arxiv.org/abs/2103.12895) | Six US strawberry series, nine locations, ten-minute grid | Matched comparisons and held-out prediction on released values |
| [Berry et al. (2020)](https://doi.org/10.17632/mvr7m6mcgp.2) | Six citrus containers on one 18-day voyage, six pallet means per container | A separate test at the scale of a cooling day |
| [Paviet-Salomon et al. (2025)](https://doi.org/10.1016/j.dib.2025.111803) | Eight paired air and peel estimates from smoothed plots of one mango flight | Illustrative check of which physical quantity a contract measures |

The original [mango archive](https://doi.org/10.57745/F9UJGQ) displayed a maintenance notice through 4 January 2027 when accessed. The paper reports 31 instrumented boxes. Its eight plotted examples are a selected subset. We neither filled the other positions nor treated points on a smoothed curve as original observations. The [data register](../data/README.md) specifies provenance, licensing, checksums and processing.

The strawberry files contain 14,398 timestamps and 68,706 populated temperature cells. Li et al. aligned the series and interpolated some short gaps. We retained blanks, excluded generated text and labels, divided each recording into nonoverlapping hours and dropped 16 trailing rows across the six recordings. We required six time points at all nine locations to compare layouts fairly. The 2,397 full-length blocks include 195 empty hours and 1,735 partially observed hours. Only 467 (19.5%) qualified. We analysed partial records separately. These data include harvest and cooling. A recording is not a verified custody interval.

| Record | Complete / whole hours | Any sensor | Majority | Different decisions |
| --- | ---: | ---: | ---: | ---: |
| S1 | 0 / 524 | — | — | — |
| S2 | 19 / 436 | 4 | 4 | 0 |
| S3 | 153 / 360 | 51 | 3 | 48 |
| S4 | 131 / 360 | 60 | 3 | 57 |
| S5 | 155 / 339 | 69 | 2 | 67 |
| S6 | 9 / 378 | 2 | 2 | 0 |
| **Total** | **467 / 2,397** | **186** | **14** | **172** |

All five contributing series have at least one hour flagged by both rules. Three series contribute 439 hours and every disagreement. We report descriptive counts and sensitivity analyses. Treating each nearby hour, layout or artificial mask as an independent grower would overstate precision. See [coverage](../results/coverage.csv) and [time sensitivity](../results/time_sensitivity.csv).

## Two clauses, one fixed record

We borrowed one of the Li release's alert conditions, at least 30 minutes above 4 °C in an hour. We translated it into hypothetical terms. At each tick either any selected position or strictly more than half of the positions must exceed the cutoff. Equality does not count. A flag requires at least half the sampled ticks, including exactly three of six at ten-minute resolution. The hot position may change between ticks. A 20% deduction on an illustrative 100,000-unit invoice yields 80,000. Each hour represents a fresh counterfactual comparison. A 10% deduction would halve all monetary differences while preserving flags.

We enumerated all 511 nonempty subsets of the nine sensor positions at 4 °C. Each layout is fixed within a replay. We give every complete hour and each layout of a given size equal weight. See [all sizes](../results/all_sizes.csv) for even counts where ties matter. The [design](design.md) records the main comparisons. The time restrictions, equally weighted series, exploratory layout selection, whole-record triggers and allocation scenarios are additional checks.

![Payment sensitivity under two clauses, with counts by source recording](../results/comparison.png)

| Sensors | Layouts | Any-sensor flags | Majority flags | Mean credit under any-sensor rule |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 9 | 9.52% | 9.52% | 98,097 |
| 3 | 84 | 19.98% | 5.43% | 96,003 |
| 5 | 126 | 27.91% | 4.27% | 94,418 |
| 7 | 36 | 34.26% | 3.30% | 93,149 |
| 9 | 1 | 39.83% | 3.00% | 92,034 |

Under the any-sensor rule, adding sensors to an existing layout can only add or preserve alerts. The direction follows mathematically. The size here is 30.31 percentage points, equivalent to 6,062 fewer units of mean simulated credit before rounding. With each eligible series weighted equally, the increase is smaller, from 14.06% to 33.39%. A genuine local hot spot could warrant action even if the other eight locations look fine. Majority voting can suppress such alerts. The two policies answer different questions.

### Could a buyer select a convenient reading?

A single fixed front-bottom position flagged 14 of 467 hours. Rear-top flagged 88. Within the same hour, choosing one sensor instead of another could reverse the decision in 172 hours. Across all 36 unordered pairs per hour, 1,888 of 16,812 comparisons disagreed (11.2%). The 36.8% figure counts hours with *any* split. These distinct denominators matter. Committing location and evidence rules before dispatch removes discretion to pick a convenient reading after a dispute. We found no evidence that a buyer actually did this. [Per-layout results](../results/layouts.csv)

### Would fewer sensors suffice?

For each held-out series we selected the layout minimizing disagreements with the corresponding nine-sensor rule on the other four series. Ties use the first layout in file order. Under the any-sensor rule the best training layouts missed 165, 118, 57 and 13 flags on held-out data for one, three, five and seven positions respectively, each across 467 hours. Seven was the smallest **tested odd size** achieving at least 95% pooled agreement. The majority rule reached that target with one position, but only 14 reference hours were positive. Agreement with a rule can conceal a failure to detect rare events. No universal hardware minimum follows. [Layout selection](../results/held_out_layouts.csv)

## Timing changes the interpretation

- **Sampling phase.** At 4 °C the nine-sensor maximum flagged 186 hours. Sampling every 20 minutes flagged 185 at either phase. Sampling every 30 minutes flagged 188 to 190, depending on starting time. One warm sample then represents half an hour. Coarser monitoring can increase as well as decrease payments. [Interval and offset data](../results/sampling.csv)
- **When the comparison starts and ends.** The first 24 hours per recording gave 2 disagreements in 97 eligible hours, and the first 48 hours gave 13 in 169. Of 172 total disagreements, 159 occurred after the first 48 hours. The aligned series extend beyond the durations in Table 2 of the original descriptor. Restricting each series to the whole hours in that table gave 171 disagreements among 465 complete hours, assuming matching start times. None of these cutoffs identifies unloading times.
- **Invoice frequency.** Charging once if any hour qualifies flags all five eligible series under both rules. Requiring at least six flagged hours, whether consecutive or separated, flags three versus zero. Both counts use only the available complete hours. This comparison exposes a design choice. It cannot reconstruct actual invoices. [Record-level triggers](../results/per_record.csv)
- **Threshold.** At cutoffs of 2, 4, 6 and 8 °C the nine-sensor maximum flagged 445, 186, 71 and 69 hours. A 4 °C threshold here tests a monitoring clause. It does not diagnose spoilage or establish a safety limit. [Threshold sweep](../results/strawberry_density.csv)

## When a better temperature estimate makes a worse payment decision

We trained a separate ridge regression for each target location and held-out series. Each fit used the eight other simultaneous readings and an intercept. We fixed the penalty at 1, used the singular-value solver and excluded the target series from training. This produced 45 fits. A median of the eight peers and a rule that ignores the absent position supplied baselines. Each of 467 hours supplied nine artificial outages of one sensor for the entire hour. We scored the 25,218 hidden values and checked 4,203 alternative decisions against the unmasked rule. In a separate stress test we removed two randomly selected ticks per position and hour using seed 2027.

| One-hour outage, any-sensor clause | Mean absolute error | Root mean squared error | Extra deductions | Missed deductions | Total disagreements |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ignore the missing vote | — | — | 0 | 115 | 115 |
| Median of peers | 1.14 °C | 3.12 °C | 0 | 115 | 115 |
| Ridge regression | 1.26 °C | 2.55 °C | 117 | 102 | 219 |

A median cannot exceed the highest observed peer. Its maximum-rule decision therefore equals ignoring the gap. Regression lowered root mean squared error, raised mean absolute error and traded 13 fewer misses for 117 extra deductions. Of the 117 extras, 116 were in S3 and S5. With only two missing ticks, the model produced three extra deductions and two misses. Errors depend on the missingness pattern and the metric. We cannot infer that an extra deduction harmed a real supplier. [Model table](../results/model_comparison.csv) · [Each hidden channel](../results/masked_hours.csv)

## How much uncertainty warrants review?

We tested three distinct procedures, each answering a different question.

1. **A measured value near the threshold.** Raise and lower all measured values by a common margin. If a rule changes its decision, refer the hour. With a ±0.6 °C shift the maximum rule alone yields 73 deductions, 178 clearances and 216 referrals. The majority rule yields 14, 436 and 17. We borrowed the size of this shift from the mango study's expanded uncertainty (coverage factor 2). It is a sensitivity parameter for strawberries. It is neither a guarantee of error bounds nor a calibration claim for a different device. [Sensitivity table](../results/uncertainty.csv)
2. **Missing readings within one clause.** Compute the most and least favorable decisions by letting every missing value vote cold or hot. At zero margin under the maximum rule, 1,559 of 4,203 artificial outages already have enough observed hot readings to flag the hour. The other 2,644 require review. Under majority voting only 25 require review. Agreement with the complete record on decisive cases is guaranteed by construction. In the 1,735 naturally partial hours the same bounds leave 166 and 1,056 unresolved, respectively. No complete reference exists for those hours. Many are outside documented travel periods. [Artificial outages](../results/review_tradeoff.csv) · [Natural gaps](../results/observed_gaps.csv)
3. **A disagreement between two clauses.** On complete records, credit the full invoice if even the warmer maximum clears. Confirm a deduction only if even the cooler majority flags. Otherwise reserve the contested 20% for review. At zero margin this sends 172 hours to review and immediately clears 281 and deducts on 14. With ±0.6 °C these become 275, 178 and 14. These are distinct from referrals in the outage models. [Two-clause policy](../results/policy.csv)

### What the blockchain adds

The [local Solidity prototype](../contract/) records a commitment to the monitoring terms before assessment, a digest of the decision record and the credit outcome. A reviewer distinct from the assessor can uphold or reverse a hold. A missed deadline allows anyone to invoke expiry to release the balance. The chain authenticates neither the physical placement nor a claim of independent governance. Parties need access to the underlying records to check their digests.

The [integration test](../contract/test/Replay.t.sol) reads four Python-generated receipts for a clearance, a deduction, a disputed hour and an artificial gap. The demo uses the third procedure with zero margin and sends every known gap or model-only assessment to review. The less restrictive second procedure is a separate analysis. The contract records accounting credits locally. It handles no funds. A conclusive observed deduction is final in this prototype. An appeal mechanism for wrong measurements, independent reviewer selection and contractual liability would be needed before any real deployment.

## Do the other crops tell the same story?

The [six citrus files](../data/citrus/) describe six containers sharing one ship. We used 108 container-days of six published half-hourly pallet means, with half the daily ticks required. At 5 °C individual pallet decisions could differ on 8 days. A uniformly selected pallet triggered 49 of 648 replays (7.56%). All six pallets together triggered 12 of 108 days under the maximum clause and 9 under majority. At 3 °C and 7 °C the counts of days with mixed individual decisions were 41 and 3. This tests whether the method transfers. The size of the effect varies with the commodity, handling and threshold. [Citrus table](../results/citrus_density.csv)

In the [mango snapshot](../data/mango_sample.csv) at approximately 06:00 Thailand time, the bottom corner in Figure 3 reads about 20.5 °C in the air and 25.0 °C on the peel. Air and fruit have different thermal histories. A clause must specify what a sensor measures. A one-pixel change can alter the half-degree rounding in Figure 6. For that reason we report [a threshold sweep](../results/mango_snapshot.csv) for both pixel estimates and rounded estimates, without inferring a duration, quality outcome or payment. See the [extraction procedure](../data/mango_method.md). In a related [mango experiment](https://doi.org/10.1016/j.ijrefrig.2024.02.009), carton position did not show a discernible effect on product quality under the studied conditions.

## Who would bear the cost?

These three thought experiments extend the question beyond the sensor. The assumptions are explicit in [policy.py](../src/policy.py). None of the input datasets contains these financial transactions.

- **Shared loads and delayed damage.** Five growers each supply a 20,000-unit lot. Only one lot has a disputed event. At 20%, charging the whole load costs the other four growers 16,000 collectively. A lot-specific clause confines the exposure to 4,000. A further scenario assigns that 4,000 to a carrier when responsibility is independently established, or holds it for review when responsibility is unknown. Temperature at discovery cannot establish when damage began. A custody-aware test needs witnessed handovers, evidence of initial quality and later inspections. [Allocation scenarios](../results/pooling_scenarios.csv)
- **A successful appeal still takes time.** With an illustrative annual simple funding cost of 12%, holding 100,000 units for seven days costs about 230 units. Holding just the disputed 20,000 costs about 46. Zero cost and other rates are included. The example assumes the same review time and simple accrual over 365 days. [Delay scenarios](../results/liquidity_scenarios.csv)
- **Quality bonuses.** A 5,000-unit bonus divided equally among five growers implies 1,000 each if fully passed through. At half distribution, receipts reconcile only 2,500. The balance could represent legitimate fees, retained funds or missing records. Agreements should disclose deductions and provide receipts to each grower. [Rao and Shenoy's dairy experiment](https://doi.org/10.1016/j.jebo.2023.06.002) motivates checking distribution separately from group performance. [Bonus scenarios](../results/bonus_scenarios.csv)

## What would establish actual unfairness?

A useful field study would recruit growers, cooperatives, carriers and buyers before dispatch, set the lot and custody boundaries, and obtain permission for private invoice and inspection data. Rotate sensor locations independently of supplier identity. Record the buyer's ordinary clause and alternative clauses in advance. Run the alternatives in parallel without changing anyone's payment. Have inspectors blind to the sensor verdict grade the fruit at dispatch and arrival. Track both short-term marketability and subsequent quality under controlled storage. Link only authorized pseudonymous lot IDs to records of deductions, appeals, settlement dates and final receipts.

The primary outcome could be deductions unsupported by independent inspection and agreed custody evidence. Also measure damage missed, time to resolution, cost of extra hardware, unclaimed bonuses and results by farm size. Analyse independent shipments and growers as clusters. Decide sample size from a pilot and a jointly agreed minimum meaningful difference. Extend the [local database comparison](ledger_comparison.md) to signed records and independently governed systems to test the value of shared verification. The current study establishes how much discretion a clause can create. It does not establish that blockchain improves fairness or that any participant acted improperly.
