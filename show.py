import json
import sys
from pathlib import Path

cases = json.loads((Path(__file__).parent / "cases.json").read_text(encoding="utf-8"))
wanted = sys.argv[1:]
for case in cases:
    if len(case["rows"]) == 1 and any(case["id"].startswith(w) for w in wanted or [""]):
        print(f"{case['id']}\n{case['text']}\n")
