# Evidence register

## Strawberries

[Li, Uygun, Yu, Zhou, Yang and Chen (2026)](https://doi.org/10.1016/j.cie.2026.112240), [Cold-Chain Strawberry Multi-Sensor Dataset](https://huggingface.co/datasets/NifferLi/cold-chain-strawberry-sensors/tree/49721d635f18a266d0131c658b7af1621b674792), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Based on the six US shipments described by [Abdella, Brecht and Uysal (2021)](https://arxiv.org/abs/2103.12895). This project uses Li et al.'s aligned temperature columns. Adjustments include extracting temperatures in °C, dropping annotations, using elapsed minutes and rounding to five decimal places. The source authors resampled the series to ten minutes and allowed interpolation for short gaps. No source flag distinguishes those values from direct observations. Blank cells remain missing. Machine-generated messages and risk labels are excluded. Recording spans are longer than confirmed time in transit. These data cannot establish which party had custody at a given instant.

## Citrus

[Berry, Defraeye, Wu and Cronje (2020), Ambient-Loaded Citrus in Refrigerated Containers, v2](https://doi.org/10.17632/mvr7m6mcgp.2), Mendeley Data, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The six unmodified CSV files in citrus/ are from the [versioned archive](https://data.mendeley.com/public-api/zip/mvr7m6mcgp/download/2). Each file describes one loading temperature and packaging combination. The six pallet series are means of fruit temperatures. The six containers travelled on one vessel from Port Elizabeth to Rotterdam. The final sample at 18 elapsed days closes the last 24-hour period, so the final instant is excluded from equal-length daily windows. The files support a comparison of decisions on published cooling profiles. They supply no payment data. SHA-256 hashes from Mendeley's file API are recorded in citrus.sha256.

## Mangoes

[Paviet-Salomon et al. (2025), Data in Brief 61, 111803](https://doi.org/10.1016/j.dib.2025.111803), [open article](https://pmc.ncbi.nlm.nih.gov/articles/PMC12266549/), figures 1–8 and table 1. We use approximate numeric readings from graphs only. The linked [raw archive](https://doi.org/10.57745/F9UJGQ) was under annual maintenance during analysis. The authors describe 31 instrumented boxes. We did not download 31 raw traces. The article's images are not redistributed.

All simulated invoices, contract clauses, masking experiments and analysis in this project are independent of the data providers. No endorsement is implied.

See [the extraction audit](STRAWBERRY.md) and [mango calibration instructions](mango_method.md).
