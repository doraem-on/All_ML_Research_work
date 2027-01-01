# Study design

**The quantity of interest is a changed payment for an unchanged observation period.** The unit of analysis is a time window, not a new farm, grower or independent shipment. Use one hypothetical 100,000-unit invoice per decision, with a 20,000-unit deduction. Each replay is an alternative decision. Never sum the invoices into grower losses.

## Primary analysis

Use the ten-minute grid in the [Li et al. strawberry release](https://huggingface.co/datasets/NifferLi/cold-chain-strawberry-sensors) based on [Abdella, Brecht and Uysal](https://arxiv.org/abs/2103.12895). Keep the entire recorded series, including pre-cooling where present. Segment each series from its first row into six-row blocks. Retain only consecutive, complete hours across nine locations for matched comparisons. Report attrition by shipment and preserve source gaps. The source has already aligned and interpolated short gaps. “Complete” refers to the release, not the original devices.

Use the 30-minute heat condition from the release's alert logic as an illustrative contract clause. Flag an hour if at least three of six ten-minute samples have any selected location strictly above 4 °C. These samples need not be consecutive. Also run 2, 6 and 8 °C and a different rule requiring a strict majority of selected locations at that instant. No threshold here is a recommendation for food safety, a real contract or a biological definition of spoilage.

- **Placement and density.** Evaluate all choices of 1, 3, 5, 7 and 9 positions. For each width, average over equally weighted choices within the same hour. Compare each decision with the same rule using all nine. Report rates per journey and pooled over hours. Under the maximum rule a new location can only reveal additional breaches. The magnitude and cost of that sensitivity matter. Use the majority comparison to check how strongly the result depends on the chosen rule.
- **Frequency.** Keep the same nine sensors. Compare samples every 10, 20 and 30 minutes with all possible starting phases. Require at least half the represented hour over the limit. Sampling phase and rounding can both affect decisions.
- **Uncertainty.** Move readings together by ±0.6 °C in a sensitivity analysis. This is a borrowed scenario from the mango paper, not a specification for the strawberry loggers. Flag records where the lower and upper decisions disagree. Vary this margin. Compare referrals and coverage.
- **Missing evidence.** Withhold each position for one complete hour in turn. Fit a regression using the remaining positions on other journeys only. Compare with peer median and ignoring the missing logger. Measure temperature error, extra deductions and missed flags against the released full record. Use a second, random dropout test. Never train on the target shipment or use derived warning labels.
- **Decision safeguards.** Compare ordinary settlement with review for inconclusive readings. A missing sensor could have been above or below the limit. Check both possibilities before deciding whether observed evidence is sufficient. A review protects only the contested amount. Report the cost of review and the possible cost of delay as scenarios, alongside automatic disagreements.

## Replication and scope

Use the six [Berry et al. citrus cooling files](https://doi.org/10.17632/mvr7m6mcgp.2) as a separate stress test. Use 24-hour blocks, 30-minute pallet averages and thresholds of 3, 5 and 7 °C. Test the effect of the selected pallet under maximum and strict majority rules. These are six containers on one voyage, with processed averages. Never pool the crops.

Use a midflight cross-section of published mango figures to check whether air and fruit surface channels tell different stories. Treat the readings as approximate and keep them outside model training. The full [French archive](https://doi.org/10.57745/F9UJGQ) was unavailable during year-end maintenance on 1 January 2027. This document records the analysis choices locally before calculating the main outcomes. It is not an external preregistration.

## Interpretation

Unobserved ownership, spoilage, contractual obligations and payment receipts prevent conclusions about actual loss, responsibility or deliberate behavior. Complete-case selection can favor better-connected locations. Short windows from the same journey share conditions, and the six journeys are a convenience sample. Report counts and between-journey variation. Avoid tests that treat sensor combinations, masks or repeated windows as independent shipments.
