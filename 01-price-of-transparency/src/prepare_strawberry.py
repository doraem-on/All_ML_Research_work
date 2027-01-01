"""Fetch and extract Li et al.'s CC BY 4.0 strawberry benchmark (doi:10.1016/j.cie.2026.112240).

Run with Python 3.12 and duckdb==1.4.4. The CSV is an adaptation of the
temperature columns only. It preserves upstream interpolation and missingness.
"""
import argparse
import csv
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

import duckdb

REV = "49721d635f18a266d0131c658b7af1621b674792"
BASE = f"https://huggingface.co/datasets/NifferLi/cold-chain-strawberry-sensors/resolve/{REV}/data"
HASHES = (
    "4448e846612dd0739083ab3a3395167989e4324180f8b82c51c559728df4f04d",
    "a5a92e4c22ff1744bfff87defa001f58d00fa2866880e716a5449e5123913204",
    "58d2e44b5a9e579a0f1791bf15f290607f5a3ae20f5a3bf7fcf413958caea7b7",
    "3fc9af62b8896095fc41cb1a9d43d491c818549f323f79181123e4ac7866fcb2",
    "01528f4936f5bbb6abad7df695cc96f56458576c2c687c604584949c4379e393",
    "f022290e0ade3a6674a3ddb42615ea1cda1c9d5e060dd4dc1a6512618b9db6c8",
)
SENSORS = [f"{x}_{y}" for x in ("Front", "Middle", "Rear") for y in ("Top", "Middle", "Bottom")]


def extract(cache):
    for seq, expected in enumerate(HASHES, start=1):
        path = cache / f"s{seq}.parquet"
        if not path.exists():
            with urlopen(f"{BASE}/s{seq}-00000-of-00001.parquet", timeout=45) as response:
                content = response.read()
            if sha256(content).hexdigest() != expected:
                raise ValueError(f"Unexpected data from source for {path.name}")
            path.write_bytes(content)
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected data in {path}")
        data = duckdb.read_parquet(str(path)).select("Time, shipment_id, " + ", ".join(SENSORS))
        for idx, (stamp, label, *temps) in enumerate(data.fetchall()):
            time = (datetime.strptime(stamp, "%Y/%m/%d %H:%M") if "/" in stamp
                    else datetime.fromisoformat(stamp))
            if idx == 0:
                start = time
            if time != start + timedelta(minutes=10 * idx) or label != f"S{seq}":
                raise ValueError(f"Inconsistent source grid in {path} at row {idx}")
            # Suppress Parquet float32 conversion noise, preserve nulls with empty cells.
            yield [label, 10 * idx, *(None if t is None else round(t, 5) for t in temps)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path("strawberry_cache"))
    parser.add_argument("--output", type=Path, default=Path("strawberry.csv"))
    args = parser.parse_args()
    args.cache.mkdir(exist_ok=True, parents=True)
    rows = list(extract(args.cache))
    if len(rows) != 14398:
        raise ValueError("Unexpected release row count")
    args.output.parent.mkdir(exist_ok=True, parents=True)
    with args.output.open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(["shipment", "time_min", *SENSORS])
        writer.writerows(rows)
    print(f"{len(rows)} rows, {sum(t is not None for row in rows for t in row[2:])} populated cells")
