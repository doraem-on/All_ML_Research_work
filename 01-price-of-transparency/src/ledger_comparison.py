"""Replay initial settlement in SQLite and export the same cases for Foundry."""
import csv
import hashlib
import json
from pathlib import Path
import sqlite3

OUT = Path(__file__).resolve().parents[1] / "results"
RECEIPTS = OUT / "receipts"

# State ordinals match Shipment.State. The application authenticates the
# caller before binding :actor. SQLite itself does not authenticate identities.
SCHEMA = """
CREATE TABLE terms (
    id TEXT PRIMARY KEY, commitment BLOB NOT NULL,
    assessor TEXT NOT NULL, closes INTEGER NOT NULL
);
CREATE TABLE assessment (
    id TEXT PRIMARY KEY, digest BLOB NOT NULL, kind INTEGER NOT NULL,
    breach INTEGER NOT NULL,
    state INTEGER GENERATED ALWAYS AS
        (CASE WHEN kind <> 0 THEN 1 WHEN breach THEN 3 ELSE 2 END) STORED,
    credit INTEGER GENERATED ALWAYS AS
        (CASE WHEN state = 2 THEN 100000 ELSE 80000 END) STORED
);
"""
SUBMIT = """
INSERT INTO assessment(id, digest, kind, breach)
SELECT id, :digest, :kind, :breach FROM terms
WHERE id = :id AND assessor = :actor AND commitment = :terms
  AND :elapsed < closes AND length(:digest) = 32 AND :digest <> zeroblob(32)
ON CONFLICT(id) DO NOTHING
"""


def replay(db):
    terms = (RECEIPTS / "terms.json").read_bytes()
    digest = hashlib.sha256(terms).digest()
    deadline = json.loads(terms)["submit_seconds"]
    db.executescript(SCHEMA)
    rows = []
    with (OUT / "hourly_audit.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            # The compact record is the ordered audit row without a line ending.
            record = ",".join(row.values())
            identity = row["shipment"] + "/" + row["start_min"]
            counts = [int(row[f"hot_at_{m}m"]) for m in range(0, 60, 10)]
            breach = sum(n > 0 for n in counts) >= 3
            majority = sum(n >= 5 for n in counts) >= 3
            if (int(row["any_flag"]), int(row["majority_flag"])) != (breach, majority):
                raise ValueError(f"Inconsistent audit row {identity}")
            kind = 2 if breach != majority else 0  # Uncertain or Observed
            db.execute("INSERT INTO terms VALUES (?, ?, 'assessor', ?)", (identity, digest, deadline))
            request = dict(id=identity, terms=digest, actor="assessor", elapsed=0, kind=kind,
                           breach=breach, digest=hashlib.sha256(record.encode()).digest())
            for change in (dict(actor="buyer"), dict(terms=bytes(32)), dict(elapsed=deadline)):
                if db.execute(SUBMIT, request | change).rowcount != 0:
                    raise RuntimeError(f"Invalid submission accepted for {identity}")
            if db.execute(SUBMIT, request).rowcount != 1 or db.execute(SUBMIT, request).rowcount:
                raise RuntimeError(f"Submission not accepted exactly once for {identity}")
            state, credit, stored = db.execute(
                "SELECT state, credit, digest FROM assessment WHERE id = ?", (identity,)
            ).fetchone()
            if stored != request["digest"] or stored == hashlib.sha256((record + " ").encode()).digest():
                raise RuntimeError(f"Record verification failed for {identity}")
            rows.append(dict(breach=breach, credit=credit, digest="0x"+stored.hex(),
                             kind=kind, record=record, state=state))
    if len(rows) != 467:
        raise ValueError("Expected the 467 complete windows of the reference study")
    db.commit()
    for state, n, credit in db.execute(
        "SELECT state, count(*), sum(credit) FROM assessment GROUP BY state ORDER BY state"
    ):
        print(("Pending", "Review", "Paid", "Deducted")[state], n, credit)
    return digest, rows


def main():
    db = sqlite3.connect(":memory:")
    try:
        terms, rows = replay(db)
    finally:
        db.close()
    # One case per line for reviewable diffs. Forge decodes object fields in key order.
    entries = ",\n".join(json.dumps(row, separators=(",", ":")) for row in rows)
    text = '{"terms":"0x' + terms.hex() + '","cases":[\n' + entries + '\n]}\n'
    (RECEIPTS / "sqlite.json").write_text(text, encoding="utf-8")
    print("SQLite checks passed. Run the separate Foundry parity test for EVM verification.")


if __name__ == "__main__":
    main()
