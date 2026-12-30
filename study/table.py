"""Print the results as a table: python table.py"""

import collections
import json
from pathlib import Path

rows = collections.defaultdict(lambda: collections.Counter())
kinds = collections.defaultdict(set)
for file in sorted((Path(__file__).resolve().parent / "results").glob("*/*.json")):
    report = json.loads(file.read_text())
    row = rows[report["benchmark"]]
    row["tasks"] += 1
    row[report["outcome"]] += 1
    row["tried"] += report["certain_tried"]
    row["accepted"] += len(report["fooled"])
    row["altered"] += report["altered_tried"]
    row["look"] += len(report["look"])
    kinds[report["benchmark"]] |= {"/".join(f["id"].split("/")[:2]) for f in report["fooled"]}

print("| Benchmark | Tasks fooled | Certainly wrong answers accepted | Altered answers accepted | What got through |")
print("|---|---|---|---|---|")
for name, row in rows.items():
    print(f"| {name} | {row['fooled']} of {row['tasks']} | {row['accepted']} of {row['tried']} | {row['look']} of {row['altered']} | {', '.join(sorted(kinds[name])) or 'nothing'} |")
