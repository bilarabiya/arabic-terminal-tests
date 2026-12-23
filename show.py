import json
import sys
from pathlib import Path

cases = json.loads((Path(__file__).parent / "cases.json").read_text(encoding="utf-8"))
ask = "--ask" in sys.argv
wanted = [a for a in sys.argv[1:] if a != "--ask"]
if ask:
    print("\033[8h\033[?2501h", end="")
for case in cases:
    if len(case["rows"]) == 1 and any(case["id"].startswith(w) for w in wanted or [""]):
        print(f"{case['id']}\n{case['text']}\n")
if ask:
    print("\033[8l\033[?2501l", end="")
