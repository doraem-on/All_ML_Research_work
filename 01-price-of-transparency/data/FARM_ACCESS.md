# Who could challenge a deduction by phone?

Our [source data](https://doi.org/10.1371/journal.pone.0259319.s001) come from P. Rajkhowa and M. Qaim (2021), [Personalized digital extension services and agricultural performance: Evidence from smallholder farmers in India](https://doi.org/10.1371/journal.pone.0259319), *PLOS ONE* 16(10), e0259319. The authors interviewed vegetable-growing households in 20 villages in Mayurbhanj district, Odisha, India, from January through March 2019. We computed these unweighted cross-tabulations from the published [S1 Excel file](https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0259319.s001) and [variable dictionary](https://doi.org/10.1371/journal.pone.0259319.s002), attributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

| Operated acres | Heads who owned a mobile phone / surveyed households | Subscribers / eligible members |
| --- | ---: | ---: |
| Under 2.5 | 227/368 (61.7%) | 99/131 (75.6%) |
| 2.5 to under 5 | 245/330 (74.2%) | 154/202 (76.2%) |
| 5 to under 10 | 243/311 (78.1%) | 156/203 (76.8%) |
| 10 or more | 79/96 (82.3%) | 56/67 (83.6%) |
| All | 794/1,105 (71.9%) | 465/603 (77.1%) |

The observed phone ownership gap between the outer acreage groups was 20.6 percentage points. Yet **111 of 465 subscribing households (23.9%) had a head who did not own a mobile phone**. Membership in the farmer producer organisation determined eligibility for Blooom, later renamed Farmex. The organisation head operated the advisory platform on members’ behalf. This suggests testing a representative-assisted appeal option alongside a personal phone channel.

These variables do not measure smartphone or internet access, appeals, cold-chain sensors, missing readings or payment outcomes. Someone else in a household could own a phone. This historical local comparison cannot establish causality or represent present-day India. We use it separately from shipment simulations and assign no outage probabilities by acreage.

## Reproduce

Run `python src/farm_access.py --output data/farm_access.csv` with Python 3.12 and `xlrd==2.0.2`. The script checks the workbook digest in memory and exports aggregate counts only. It uses operated acres (`OPLAND`), head’s mobile ownership (`HH_Mobile`), membership (`FPO`) and subscription (`FARMEX`). All four fields are complete for all 1,105 sampled households. The article used 1,028 observations for its broader analysis because it needed additional variables. Our acreage bands include the lower boundary. Operated land may include leased land.
