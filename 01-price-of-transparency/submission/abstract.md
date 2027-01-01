# The Price of Transparency in Agricultural Smart Contracts

## Extended abstract

Which thermometer should decide what a strawberry grower earns? In one shipment record, one front sensor read 4.1 to 4.2 °C at six successive checks. The other eight never exceeded 2.7 °C that hour. A grower and a buyer could agree on every reading and still dispute a 20% deduction.

In our simulations, changing one smart contract clause reversed 172 of 467 hourly decisions. Switching from a conventional database to a local blockchain changed none of the initial settlements.

We examined six US strawberry shipment records.[^1] Of 2,397 hours, only 467 from five records were complete on the published grid, which includes interpolated readings. We tested all 511 sensor layouts. An hour qualified for a deduction if temperatures exceeded 4 °C at three or more of six ten-minute checks. One clause counted any warm sensor at each check. The other required a strict majority.

One sensor flagged 9.5% of hours on average. With nine, the any-sensor clause flagged 39.8% and the majority clause 3.0%. Choosing a sensor after seeing each hour could yield 14 to 186 flags.

We simulated one USD 10,000 invoice per record. Both clauses reduced all five invoices when one flagged hour sufficed. With six flagged hours required, replacing one randomly placed sensor with nine reduced average grower receipts by USD 847 under the any-sensor clause and increased them by USD 353 under majority voting, after equipment costs.[^2] Counting only the first 48 hours excluded 159 of the 172 disagreements and turned that gain into a USD 92 loss.

Pallet choice mattered on eight of 108 citrus container-days at 5 °C. Mango plots illustrated differences between air and peel temperatures. In apple storage, switching between them reversed 33 of 916 majority decisions at 2 °C.[^3]

We simulated 4,203 one-hour sensor outages. Compared with the median of the remaining sensors, ridge regression trained on other shipments cut root mean squared temperature error from 3.12 °C to 2.55 °C. Yet disagreements with the complete record rose from 115 to 219 under the any-sensor clause. The model missed 13 fewer flags but added 117 deductions.

We tested AI-assisted review, assuming a review cost one tenth as much as either error. A classifier using the missing sensor’s earlier reading referred 93 cases and disagreed on 23 of 4,110 automatic decisions. A simpler rule referred unresolved cases with warm or missing prior readings. It required 60 more reviews and left 11 disagreements.

When the clauses disagreed, both payment systems credited 80% and held the balance for review. Our printable receipt shows growers what to challenge. Lowering the front sensor’s readings by just 0.1 °C would clear the opening case.

In a separate survey of 1,105 Odisha farm households, phone ownership among household heads was 20.6 percentage points lower in the smallest acreage group than in the largest.[^4] Actual losses require verification against inspections, custody records and invoices. Before dispatch, growers and buyers could test disputed cases together and agree how cooperatives can help growers appeal offline.

**Keywords** Cold chains, blockchain, smart contracts, cost-sensitive learning, smallholders, traceability

[^1]: H. Li et al., [Cold-Chain Strawberry Multi-Sensor Dataset](https://huggingface.co/datasets/NifferLi/cold-chain-strawberry-sensors/tree/49721d635f18a266d0131c658b7af1621b674792) (2026), S1–S6, based on [Abdella et al.](https://arxiv.org/abs/2103.12895) (2021).
[^2]: Elitech, [LogEt-1 Single-Use Temperature Data Logger](https://www.elitechus.com/collections/food-data-logger/products/elitech-loget-1-temperature-data-logger-single-use-pdf-report-usb-port-16000-points), US$169.99 for ten (1 January 2027). Records weighted equally.
[^3]: R. Jedermann et al., [Air, Surface and Dew Point Temperature During Apple Storage](https://doi.org/10.17632/h4sghvyjyt.2) (2026). T. Berry et al., [Ambient-Loaded Citrus in Refrigerated Containers](https://doi.org/10.17632/mvr7m6mcgp.2) (2020). Y. Paviet-Salomon et al., [Mango Shipment from Thailand to France](https://doi.org/10.1016/j.dib.2025.111803) (2025), figs. 1–8.
[^4]: P. Rajkhowa and M. Qaim, [Personalized Digital Extension Services and Agricultural Performance](https://doi.org/10.1371/journal.pone.0259319) (2021), S1 data. Phone ownership was 61.7% below 2.5 acres and 82.3% at 10 acres or more.
