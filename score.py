"""Vietnamese ASR evaluation with no third-party dependencies (Python 3.10+)."""
import argparse
import csv
import json
import unicodedata
from collections import Counter
from pathlib import Path

REGIONS = ("north", "central", "south", "unknown")


def normalize(text):
    """Keep accents and numbers. Treat punctuation as boundaries."""
    text = unicodedata.normalize("NFC", text.lower())
    return " ".join("".join(
        " " if unicodedata.category(ch).startswith("P") else ch for ch in text
    ).split())


def edits(a, b):
    """Levenshtein distance in O(min(len(a), len(b))) memory."""
    if len(b) > len(a):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j-1] + (x != y)))
        prev = cur
    return prev[-1]


def read_rows(path, field="hypothesis"):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        header = reader.fieldnames or []
        if len(set(header)) != len(header) or not {"id", "region", "reference", field} <= set(header):
            raise ValueError(f"Expected unique headers including id,region,reference,{field}")
        rows, seen = [], set()
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"Check CSV quoting at line {reader.line_num}")
            row = {k: v.strip() for k, v in row.items()}
            if not row["id"] or row["id"] in seen:
                raise ValueError(f"Missing or duplicate id at line {reader.line_num}")
            seen.add(row["id"])
            if row["region"] not in REGIONS or not normalize(row["reference"]):
                raise ValueError(f"Invalid region or empty reference at line {reader.line_num}")
            rows.append(row)
        if not rows:
            raise ValueError("Empty input")
        return rows


def evaluate(rows):
    counts = {k: Counter() for k in ("overall", *REGIONS)}
    for row in rows:
        ref = normalize(row["reference"])
        hyp = normalize(row["hypothesis"])
        r, h = ref.replace(" ", ""), hyp.replace(" ", "")
        item = Counter(clips=1, tokens=len(ref.split()), chars=len(r),
                       token_errors=edits(ref.split(), hyp.split()), char_errors=edits(r, h))
        for group in ("overall", row["region"]):
            counts[group].update(item)
    return {key: dict(c, wer_pct=round(100*c["token_errors"]/c["tokens"], 4),
                      cer_pct=round(100*c["char_errors"]/c["chars"], 4))
            for key, c in counts.items() if c}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("predictions", type=Path)
    args = parser.parse_args()
    print(json.dumps(evaluate(read_rows(args.predictions)), indent=2))
