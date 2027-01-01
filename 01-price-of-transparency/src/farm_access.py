"""Rebuild an aggregate-only cross-tab from the 2019 Odisha survey.

Run with Python 3.12 and xlrd==2.0.2. Downloaded workbook stays in memory.
The optional --xls argument lets a user supply a local copy of the same file.
"""

import argparse
import csv
from collections import Counter
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

import xlrd

SOURCE = ("https://journals.plos.org/plosone/article/file?"
          "type=supplementary&id=10.1371/journal.pone.0259319.s001")
DIGEST = "2ebbfd36e91e6860b06f5d98caafec5265b7d1e9731d85ea6462d11920918499"
BANDS = ("<2.5", "2.5 to <5", "5 to <10", ">=10")
FIELDS = ("OPLAND", "HH_Mobile", "FPO", "FARMEX")


def summarize(data):
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("Workbook digest mismatch. Review the source before recomputing.")
    tab = xlrd.open_workbook(file_contents=data).sheet_by_name("Sheet1")
    columns = [tab.row_values(0).index(key) for key in FIELDS]
    counts = {key: Counter() for key in (*BANDS, "All")}
    for i in range(1, tab.nrows):
        acres, phone, member, subscriber = (tab.cell_value(i, j) for j in columns)
        if (not isinstance(acres, (int, float)) or not 0 < acres < float("inf")
                or not {phone, member, subscriber} <= {0, 1}
                or subscriber > member):
            raise ValueError("Incomplete or inconsistent record")
        band = BANDS[sum(acres >= edge for edge in (2.5, 5, 10))]
        for key in (band, "All"):
            counts[key].update(households=1, head_owns_mobile=int(phone),
                               members=int(member), subscribers=int(subscriber),
                               subscribers_head_without_mobile=int(subscriber and not phone))
    if counts["All"]["households"] != 1105:
        raise ValueError("Unexpected sample size")
    for key, c in counts.items():
        yield {
            "operated_acres": key,
            **c,
            "head_owns_mobile_pct": round(100 * c["head_owns_mobile"] / c["households"], 2),
            "subscriber_pct_of_members": round(100 * c["subscribers"] / c["members"], 2),
            "head_without_mobile_pct_of_subscribers": round(
                100 * c["subscribers_head_without_mobile"] / c["subscribers"], 2
            ),
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xls", type=Path)
    parser.add_argument("--output", type=Path, default=Path("farm_access.csv"))
    opts = parser.parse_args()
    if opts.xls:
        content = opts.xls.read_bytes()
    else:
        with urlopen(SOURCE, timeout=60) as response:
            content = response.read()
    results = list(summarize(content))
    opts.output.parent.mkdir(parents=True, exist_ok=True)
    with opts.output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=results[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
