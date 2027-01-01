"""Adapt Jedermann et al., Mendeley Data v2, DOI 10.17632/h4sghvyjyt.2, CC BY 4.0."""
import argparse
import csv
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import math
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

URL = "https://data.mendeley.com/public-api/zip/h4sghvyjyt/download/2"
INNER = "TTH_ColdRoom_June19.zip"
DIGEST = "06f2a85ca1590046e419823d14a65d98574b0ca0b0a43a6ef1b27f9df8d4ad42"
DEVICES = "BEGHI"


def extract(source, output):
    with ZipFile(source) as outer:
        name, = [n for n in outer.namelist() if n.endswith("/" + INNER)]
        payload = outer.read(name)
    if sha256(payload).hexdigest() != DIGEST:
        raise ValueError("Unexpected inner archive digest")
    with ZipFile(BytesIO(payload)) as z, output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["series", "time_min", *(p + d for p in ("air_", "surface_") for d in DEVICES)])
        common = None
        for trial in ("t2", "t3", "t4", "t5"):
            base = f"TTH_ColdRoom/{trial}/{trial}."
            meta = z.read(base + "_SensorList.txt").decode("latin1").splitlines()
            valid = {r[0][4:] for r in csv.reader(meta, delimiter="\t")
                     if len(r) >= 5 and r[0].startswith("Lora") and r[4].strip() == "y"}
            common = valid if common is None else common & valid
            series, starts, ends = [], [], []
            for device in DEVICES:
                lines = z.read(base + "Lora" + device + ".txt").decode("latin1").splitlines()
                if [s.strip() for s in lines[1].split("\t")][1:4] != ["seconds1970", "T_Air", "T_Surf"]:
                    raise ValueError("Unexpected columns")
                nearest, times = {}, []
                for row in csv.reader(lines[2:], delimiter="\t"):
                    stamp, air, surface = map(float, row[1:4])
                    if not all(map(math.isfinite, (stamp, air, surface))):
                        continue
                    times.append(stamp)
                    k = math.floor(stamp / 600)
                    item = (abs(stamp - k * 600 - 300), stamp, air, surface)
                    if k not in nearest or item[:2] < nearest[k][:2]:
                        nearest[k] = item
                series.append(nearest)
                starts.append(min(times))
                ends.append(max(times))
            start = math.ceil(max(starts) / 3600) * 6
            end = math.floor(min(ends) / 3600) * 6
            present = []
            for k in range(start, end):
                pairs = [s[k][2:] if k in s else (None, None) for s in series]
                present.append(sum(a is not None for a, _ in pairs))
                writer.writerow([trial.upper(), (k - start) * 10, *(v for channel in zip(*pairs) for v in channel)])
            complete = sum(min(present[i:i+6]) == 5 for i in range(0, len(present), 6))
            print(trial, *(datetime.fromtimestamp(t*600, timezone.utc).isoformat() for t in (start, end)),
                  len(present), "bins,", sum(present), "pairs,", complete, "complete hours")
        if common != set(DEVICES):
            raise ValueError(f"Unexpected intersection of valid sensor identifiers {common}")
    print(sha256(output.read_bytes()).hexdigest(), output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="Local copy of the outer ZIP. Otherwise download v2.")
    parser.add_argument("--output", type=Path, default=Path("apple.csv"))
    args = parser.parse_args()
    source = args.archive
    if source is None:
        with urlopen(URL, timeout=150) as response:
            source = BytesIO(response.read())
    extract(source, args.output)
