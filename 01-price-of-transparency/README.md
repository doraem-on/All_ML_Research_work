# The Price of Transparency

**Can a change in monitoring change what a grower gets paid for the same cargo?** We replayed temperature records under alternative payment clauses. We also asked whether a machine learning model that estimates temperature more accurately necessarily makes better payment decisions.

[Extended abstract](submission/abstract.md) · [Word file](submission/abstract.docx) · [Research report](docs/report.md) · [Literature review](docs/literature.md) · [Data and credits](data/README.md) · [Study design](docs/design.md) · [Settlement contract](contract/README.md)

![The any-sensor rule flags 39.8% of complete strawberry hours with nine sensors. A majority rule flags 3.0%. All 172 disagreements come from three records.](results/comparison.png)

## What the experiment found

- Of 2,397 whole hours in six published strawberry series, 467 hours across five series had all nine readings at all six time points. For **172 of those 467 hours**, changing the single location could reverse the simulated payment decision. Two locations picked without replacement disagreed in 11.2% of all paired comparisons.
- A contract that charges once if any hour qualifies would flag **all five eligible records under both rules**. A six-hour trigger flagged three under the any-sensor rule and none under majority. Small changes in the time clause can determine whether the sensor choice matters at invoice level.
- In 4,203 masked replays, a learned model reduced root mean squared temperature error compared with the peer median, yet raised decision mismatches from **115 to 219**. The reference was the unmasked grid, not independent proof of fruit damage.

No farmer payments, quality verdicts or legal responsibilities were observed. All money and policy terms are simulated. This is a sensitivity study of selected recorded periods.

## Try the experiment

Download [the offline explorer](results/explorer.html) and open it locally in a browser. Pick a recording and hour, click sensor positions, and compare the two payment rules. Everything is embedded. GitHub's file viewer shows the source.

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

The [data register](data/README.md) links all sources. For an optional fresh extraction of the [strawberry subset](data/STRAWBERRY.md), install `duckdb==1.4.4` and run `python src/prepare_strawberry.py --cache .cache/strawberry --output data/strawberry.csv` from the project folder. The [mango method](data/mango_method.md) documents the visual transcription. No access keys, live blockchain or private data are required.

The Word file can be rebuilt separately with `python -m pip install python-docx` and `python src/build_abstract.py`. The manuscript text in [abstract.md](submission/abstract.md) is the source for the export.

## Repository map

| Path | Contents |
| --- | --- |
| [data](data/) | Aligned strawberry temperatures, six citrus files and eight approximate pairs read from mango plots |
| [src](src/) | Data checks, machine learning, sampling, contract policy experiments, chart and interactive explorer |
| [results](results/) | Decision tables, sensitivity checks and receipts, with a [file guide](docs/results.md) |
| [tests](tests/) | Boundary cases, withheld-series isolation, input checks and independent counts |
| [contract](contract/) | Local Solidity ledger, deadline and access tests, replay of four Python-generated receipts |
| [docs](docs/) | Evidence review, design, findings, limitations and testable follow-up studies |
| [submission](submission/) | Extended abstract in Markdown and editable Word formats |
