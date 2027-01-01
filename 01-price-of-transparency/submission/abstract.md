# The Price of Transparency in Agricultural Smart Contracts

## Extended abstract

One thermometer in a strawberry load read 4.1 to 4.2 °C at six successive checks. The other eight never exceeded 2.7 °C that hour. Should the grower lose a fifth of the invoice? A blockchain can help verify the record. The contract determines what counts as a breach.

We examined six public US strawberry records.[^1] Of 2,397 hours, only 467 from five records were complete on the published grid, which includes interpolated readings. We tested all 511 sensor layouts. A simulated 20% deduction required at least three of six ten-minute samples above 4 °C. At each sample, one clause counted any warm sensor and another required a strict majority.

One sensor flagged 9.5% of hours on average. With nine, the rate rose to 39.8% under the first clause and fell to 3.0% under the second. Choosing a sensor after seeing each hour could yield 14 to 186 flags. Of 172 disagreements, 159 came after the first 48 hours.

Both clauses flagged all five records when one qualifying hour sufficed. Requiring six changed the economics. On a hypothetical USD 10,000 invoice, replacing one randomly placed logger with nine left the grower USD 847 worse off on average under the first clause and USD 353 better off under the second, including equipment costs.[^2] Limiting the comparison to the first 48 hours turned that gain into a USD 92 loss.

We simulated 4,203 one-hour sensor outages, training models on other shipments. Compared with the median of the remaining sensors, ridge regression reduced root mean squared temperature error from 3.12 °C to 2.55 °C. Yet disagreements with the complete any-sensor decision rose from 115 to 219, including 117 extra deductions.

When should AI defer to a reviewer? We assumed a review cost one tenth as much as either error. A classifier using the sensor’s reading an hour earlier referred 93 cases and disagreed with the full record on 23 of 4,110 automatic decisions. A simpler rule referred 153 cases with warm or missing prior readings. It disagreed on 11 of the remaining 4,050 decisions.

In apple storage, switching from air to fruit surface temperature changed 33 of 916 majority decisions at 2 °C. At 5 °C, pallet choice changed decisions on eight of 108 citrus container-days. Eight published mango plots illustrated differences between air and peel temperatures.[^3]

Our local blockchain contract and SQLite database matched on all 467 initial settlements. When clauses disagreed, both credited 80% and held the balance for review. Allowing a common shift of ±0.6 °C increased referrals from 172 to 275. A printable receipt shows which readings mattered and what would reverse the decision.

In a separate survey of 1,105 Odisha farm households, phone ownership among household heads was 20.6 percentage points lower in the smallest acreage group than in the largest.[^4] Cooperatives could help growers appeal offline.

Growers and buyers could replay past cases together before signing. Establishing actual damage, responsibility and loss still requires inspections, custody records and invoices.

**Keywords** Cold chains, blockchain, smart contracts, cost-sensitive learning, smallholders, traceability

[^1]: H. Li et al., [Cold-Chain Strawberry Multi-Sensor Dataset](https://huggingface.co/datasets/NifferLi/cold-chain-strawberry-sensors/tree/49721d635f18a266d0131c658b7af1621b674792) (2026), S1–S6, based on [Abdella et al.](https://arxiv.org/abs/2103.12895) (2021).
[^2]: Elitech, [LogEt-1 Single-Use Temperature Data Logger](https://www.elitechus.com/collections/food-data-logger/products/elitech-loget-1-temperature-data-logger-single-use-pdf-report-usb-port-16000-points), US$169.99 for ten (1 January 2027). Records weighted equally.
[^3]: R. Jedermann et al., [Air, Surface and Dew Point Temperature During Apple Storage](https://doi.org/10.17632/h4sghvyjyt.2) (2026). T. Berry et al., [Ambient-Loaded Citrus in Refrigerated Containers](https://doi.org/10.17632/mvr7m6mcgp.2) (2020). Y. Paviet-Salomon et al., [Mango Shipment from Thailand to France](https://doi.org/10.1016/j.dib.2025.111803) (2025), figs. 1–8.
[^4]: P. Rajkhowa and M. Qaim, [Personalized Digital Extension Services and Agricultural Performance](https://doi.org/10.1371/journal.pone.0259319) (2021), S1 data. Phone ownership was 61.7% below 2.5 acres and 82.3% at 10 acres or more.
