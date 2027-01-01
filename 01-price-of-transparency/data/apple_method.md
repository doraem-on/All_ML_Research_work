# Independent validation with paired apple temperatures

**Source.** Reiner Jedermann, Tuany Gabriela Hoffmann, Daniel Alexandre Neuwald, Felix Büchele and Pramod Vasantrao Mahajan (2026). [Air, surface and dew point temperature under high humidity conditions during commercial cold storage of apples](https://doi.org/10.17632/h4sghvyjyt.2). Mendeley Data, version 2, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The adapted table retains that license. See the [data descriptor](https://doi.org/10.1016/j.dib.2026.113157) for sensor placement, calibration and file conventions, and the [related study](https://doi.org/10.1016/j.postharvbio.2026.114264) for the condensation experiment.

## What the data measure

Four tests in a 50-tonne commercial apple cold room near Ravensburg, Germany, covered different ventilation, atmospheric and temperature settings in 2024–25. The two readings in a pair describe air near an apple and the apple surface, in °C. They represent different physical quantities. Agreement with a particular contract clause cannot tell us which channel predicts fruit damage.

The adaptation takes **all LoRa device identifiers with valid surface probes in all four sensor lists**. There are five such IDs, B, E, G, H and I. Each ID represents one sampling point per test. Locations changed between tests. Some pairs occupy the same bin at different heights. The design supports comparisons within each test. These are repeated tests in a single room and do not constitute four independent export shipments.

| Test | First bin UTC | End, exclusive UTC | Ten-minute bins | Paired readings | Complete hours / total |
|---|---|---|---:|---:|---:|
| T2 | 2024-10-10 12:00 | 2024-10-20 16:00 | 1,464 | 7,120 | 114 / 244 |
| T3 | 2025-03-07 18:00 | 2025-03-13 09:00 | 810 | 4,050 | 135 / 135 |
| T4 | 2025-03-13 13:00 | 2025-03-17 09:00 | 552 | 2,760 | 92 / 92 |
| T5 | 2025-03-17 13:00 | 2025-04-18 06:00 | 4,566 | 22,075 | 575 / 761 |
| **Total** | | | **7,392** | **36,005** | **916 / 1,232** |

## Processing and limitations

1. Read the sensor list for each test, keeping the intersection of devices whose names start with Lora and whose T_Surf flag is y. Keep the authors' calibrated T_Air and T_Surf values. Drop humidity and unrelated channels. Exclude rows with missing timestamps or either temperature missing.
2. Use Unix seconds to avoid daylight saving time ambiguity. Within each test, take whole UTC hours beginning at or after the latest first valid reading among the five devices and ending at or before the earliest last valid reading.
3. Split those hours into consecutive ten-minute bins. For each device in a bin, use the observed pair nearest to the midpoint, preferring the earlier timestamp in a tie. Different devices may record up to ten minutes apart. Leave both fields empty if no valid pair exists in the bin. No interpolation or averaging was applied. The table preserves empty bins, but a populated bin can still contain shorter communication gaps.
4. The series column identifies T2 through T5. time_min is the start of each bin in minutes from the first retained hour of that test, starting at zero. air_B through air_I and surface_B through surface_I are ordered B, E, G, H, I. A complete hour contains six populated bins for all five pairs.

The selection includes loading and altered cooling settings. Device B accounts for 169 of the 200 empty device-bins in T2. Device G, marked for low battery in T5, accounts for 714 of that test's 755 empty device-bins. T5 contributes 575 of 916 complete hours, so pooling weights the long test heavily. Thresholds exercised here are illustrative clauses. The study provides no actual payments, contractual terms, liability rulings or quality-based settlement labels.

### Location key

The table gives stack, tier and sensor position from each test's sensor list. The letters t and h denote top and half height, and l and r indicate left and right rows.

| Test | B | E | G | H | I |
|---|---|---|---|---|---|
| T2 | 5,2,h | 3,8,t | 5,8,t | 5,3,t | 6,2,t |
| T3 | 4,4,t | 3,1,t | 3,8,h | 3,8,t | 3,4,t |
| T4 | 5,8,hr | 6,6,h | 3,8,t | 4,8,tl | 5,8,tr |
| T5 | 4,5,h | 2,8,h | 4,8,t | 4,7,t | 4,5,t |

## Reproduction

Run `python3 src/prepare_apple.py --output data/apple.csv` from the project root. The script uses the Python standard library and the [versioned outer ZIP](https://data.mendeley.com/public-api/zip/h4sghvyjyt/download/2). For an existing download, append `--archive path/to/download.zip`. The outer wrapper can be repackaged. The script verifies the embedded file before processing.

| File | SHA-256 |
|---|---|
| TTH_ColdRoom_June19.zip (inner archive) | `06f2a85ca1590046e419823d14a65d98574b0ca0b0a43a6ef1b27f9df8d4ad42` |
| apple.csv | `01de8540f1b7e5e81c5d579e26d96dab3d34572c8b5bc554669edb08addb8e08` |
