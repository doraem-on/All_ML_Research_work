# Strawberry data provenance

The temperature matrix is an adaptation of H. Li, Ö. Uygun, X. Yu, Y. Zhou, Z. Yang and C.-H. Chen (2026), [Cold-Chain Strawberry Multi-Sensor Dataset for Human-Centric Edge Monitoring](https://huggingface.co/datasets/NifferLi/cold-chain-strawberry-sensors/tree/49721d635f18a266d0131c658b7af1621b674792), released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [companion paper](https://doi.org/10.1016/j.cie.2026.112240) describes the monitoring framework.

The underlying measurements come from [Abdella, Brecht and Uysal (2021)](https://arxiv.org/abs/2103.12895). Their US strawberry study placed sensors at three heights on pallets in the front, middle and rear of a container. The original logs include harvest, precooling and transport. The public derivative converts temperatures to Celsius, aligns timestamps to a 10-minute grid and interpolates short gaps. We cannot distinguish interpolated values from directly recorded ones in that release.

## Extraction and checks

Run `python src/prepare_strawberry.py --cache .cache/strawberry --output data/strawberry.csv` with Python 3.12 and `duckdb==1.4.4`. The script verifies SHA-256 digests for the six pinned Parquet files and checks shipment labels, timestamps and row count. It replaces wall-clock time with minutes from the first available row, rounds temperature to five decimal places to suppress float32 noise and preserves missing cells as blanks. It omits all generated text, model features and risk labels. The resulting CSV is available under the same CC BY 4.0 terms.

CSV SHA-256 `ff667978d0d1dc0a36cf7ec57d8647daaa6ae95ddb1d0c859d4eae89edc5d0f1`.

| Shipment | Grid rows | Populated sensor cells | Rows with all 9 sensors | Rows with no sensors |
| --- | ---: | ---: | ---: | ---: |
| S1 | 3,146 | 9,884 | 0 | 1,121 |
| S2 | 2,616 | 9,931 | 114 | 149 |
| S3 | 2,162 | 14,333 | 923 | 0 |
| S4 | 2,162 | 11,938 | 792 | 0 |
| S5 | 2,039 | 11,459 | 939 | 0 |
| S6 | 2,273 | 11,161 | 60 | 0 |
| **Total** | **14,398** | **68,706** | **2,828** | **1,270** |

## Limits

The complete grids span roughly 14–22 days, exceeding the 2–7 day active periods in the original descriptor. Late readings may fall outside the intended shipment period. The first 24 hours can include field heat and precooling. S1 has no front-bottom or middle-bottom temperatures. Any analysis should report the window and coverage criteria and interpret the results as sensitivity to the monitoring rule. Actual temperature compliance, product damage, responsible parties and farmer payments cannot be established from these records.
