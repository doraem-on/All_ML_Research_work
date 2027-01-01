# The Price of Transparency

**Can a change in monitoring change what a grower gets paid for the same cargo?** We replayed temperature records under alternative payment clauses. We also asked whether a machine learning model that estimates temperature more accurately necessarily makes better payment decisions.

[Extended abstract](submission/abstract.md) · [Word file](submission/abstract.docx) · [Seven follow-up experiments](docs/extensions.md) · [Original analysis](docs/report.md) · [Literature review](docs/literature.md) · [Data and credits](data/README.md) · [Study design](docs/design.md) · [Settlement contract](contract/README.md)

![The any-sensor rule flags 39.8% of complete strawberry hours with nine sensors. A majority rule flags 3.0%. All 172 disagreements come from three records.](results/comparison.png)

## What the experiment found

- Of 2,397 whole hours in six published strawberry series, 467 hours across five series had all nine readings at all six time points. For **172 of those 467 hours**, changing the single location could reverse the simulated payment decision. Two locations picked without replacement disagreed in 11.2% of all paired comparisons.
- A contract that charges once if any hour qualifies would flag **all five eligible records under both rules**. A six-hour trigger flagged three under the any-sensor rule and none under majority. Small changes in the time clause can determine whether the sensor choice matters at invoice level.
- In 4,203 masked replays, a learned model reduced root mean squared temperature error compared with the peer median, yet raised decision mismatches from **115 to 219**. The reference was the unmasked grid, not independent proof of fruit damage.

No farmer payments, quality verdicts or legal responsibilities were observed. All money and policy terms are simulated. This is a sensitivity study of selected recorded periods.

## What the seven follow-up experiments add

[Read the extended findings](docs/extensions.md) · [Inspect one disputed payment](results/example_receipt.md) · [Check the ledger comparison](docs/ledger_comparison.md) · [Review the protocol](docs/extension-design.md)

- **Cost and discretion.** With six flagged hours required per hypothetical USD 10,000 invoice, paying for eight additional loggers changed average grower receipts by −USD 847 under the any-sensor rule or +USD 353 under majority. The latter became −USD 92 in the first 48 hours. The [cost table](results/invoice_cost.csv) separates equipment cost from deductions. The [selection experiment](results/selection.csv) separates prior choices from hindsight.
- **AI and review.** At equal error costs and a review fee of 0.10, a model using the missing sensor’s history referred 93 of 4,203 cases and disagreed with the complete grid on 23 of the remaining 4,110 decisions. A simpler rule referred 153 and left 11 disagreements. No actual appeal decisions were observed.
- **Reasons and access.** Printable receipts identify the readings that matter. An [outage stress test](results/outage_burden.csv) measures the share held up by missing evidence. A separate [Odisha survey](data/FARM_ACCESS.md) supports testing assisted appeals. It cannot establish discrimination in these shipments.
- **Shared records.** SQLite and local Solidity agreed on all 467 initial decisions. Separately, switching from air to apple surface readings reversed 33 of 916 majority decisions at 2 °C in [one commercial cold room](data/apple_method.md).

![The effect of eight extra loggers depends on the contract and the recorded period.](results/invoice.png)

## Try the experiment

Download [the offline explorer](results/explorer.html) and open it locally in a browser. Pick a recording and hour, click sensor positions, and compare the two payment rules. The receipt displays how much is credited, held and deducted. Save it as text or print it. Everything is embedded. GitHub's file viewer shows the source.

## Reproduce offline from the included datasets

Use Python 3.12 in this project folder. Dependency installation needs network access unless cached. The analysis itself runs offline.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/run.py
python -m unittest discover -s tests -v
```

To check the local Solidity implementation, install Foundry 1.7.1 and use Solidity 0.8.30. Run the following after the Python analysis.

```sh
cd contract
forge fmt --check
forge test -vv
```

The [data register](data/README.md) links all sources. For an optional fresh extraction of the [strawberry subset](data/STRAWBERRY.md), install `duckdb==1.4.4` and run `python src/prepare_strawberry.py --cache .cache/strawberry --output data/strawberry.csv` from the project folder. For the optional [apple extraction](data/apple_method.md), run `python src/prepare_apple.py --output data/apple.csv`. To rebuild the [farm aggregates](data/FARM_ACCESS.md), install `xlrd==2.0.2` and run `python src/farm_access.py --output data/farm_access.csv`. The [mango method](data/mango_method.md) documents the visual transcription. No access keys, live blockchain or private data are required.

The Word file can be rebuilt separately with `python -m pip install python-docx` and `python src/build_abstract.py`. The manuscript text in [abstract.md](submission/abstract.md) is the source for the export.

## Repository map

| Path | Contents |
| --- | --- |
| [data](data/) | Strawberry and apple measurements, six citrus files, eight approximate pairs read from mango plots and separate farm survey aggregates |
| [src](src/) | Data checks, machine learning, sampling, contract policy experiments, chart and interactive explorer |
| [results](results/) | Decision tables, sensitivity checks and receipts, with a [file guide](docs/results.md) |
| [tests](tests/) | Boundary cases, withheld-series isolation, input checks and independent counts |
| [contract](contract/) | Local Solidity ledger, deadline and access tests, four illustrative receipts and 467 matched SQLite decisions |
| [docs](docs/) | Evidence review, design, findings, limitations and testable follow-up studies |
| [submission](submission/) | Extended abstract in Markdown and editable Word formats |
